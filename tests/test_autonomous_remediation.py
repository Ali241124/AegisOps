"""End-to-End Autonomous Remediation Integration Tests."""
import pytest
from fastapi.testclient import TestClient
from target_services.models.recommendation_service import app as model_app, STATE as MODEL_STATE, deploy_model, reset_state
from target_services.chatbot.chatbot_service import app as chatbot_app, STATE as CHATBOT_STATE
from aegis_core.anomaly_detection.engine import AnomalyDetector
from aegis_core.safety.guardrails import SafetyGuardrailEngine
from aegis_core.core.schema import IncidentSeverity, IncidentStatus, TargetDomain, RemediationRiskLevel
from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator

model_client = TestClient(model_app)
chatbot_client = TestClient(chatbot_app)

def test_anomaly_detection_ml_drift():
    detector = AnomalyDetector()
    
    # Normal metrics
    normal_metrics = {
        "service": "recommendation-service",
        "avg_latency_ms": 25.0,
        "error_rate": 0.0,
        "feature_mean": 0.51,
        "baseline_feature_mean": 0.50
    }
    assert detector.analyze_metrics("recommendation-service", normal_metrics) is None

    # Drift metrics
    drift_metrics = {
        "service": "recommendation-service",
        "avg_latency_ms": 35.0,
        "error_rate": 0.0,
        "feature_mean": 1.45,
        "baseline_feature_mean": 0.50
    }
    incident = detector.analyze_metrics("recommendation-service", drift_metrics)
    assert incident is not None
    assert incident.domain == TargetDomain.ML_MODEL
    assert incident.severity == IncidentSeverity.HIGH
    assert "ML feature drift detected" in incident.description

def test_safety_guardrails_prevent_unauthorized_and_destructive_actions():
    safety = SafetyGuardrailEngine(allow_autonomous_remediation=True)
    
    # 1. Permitted safe action
    approved, msg, risk = safety.validate_action("switch_llm_provider", {}, IncidentSeverity.MEDIUM)
    assert approved is True
    assert risk == RemediationRiskLevel.LOW

    # 2. High risk action requiring human sign-off
    approved, msg, risk = safety.validate_action("modify_database_indexes", {}, IncidentSeverity.HIGH)
    assert approved is False
    assert "Human-In-The-Loop approval" in msg

    # 3. Forbidden destructive action
    approved, msg, risk = safety.validate_action("truncate_or_drop_data", {}, IncidentSeverity.HIGH)
    assert approved is False
    assert risk == RemediationRiskLevel.FORBIDDEN
    assert "violates safety policy" in msg

def test_model_chaos_and_remediation_lifecycle():
    # Dispatcher to handle direct in-memory call during integration test
    def in_memory_dispatch(action, params):
        if action == "deploy_validated_model":
            res = deploy_model(params.get("version"))
            return {"success": True, "details": res}
        return {"success": False, "error": "unknown"}

    def in_memory_metrics_fetcher():
        return model_client.get("/metrics").json()

    orchestrator = IncidentSupervisorOrchestrator(
        execution_dispatcher=in_memory_dispatch,
        verification_fetcher=in_memory_metrics_fetcher
    )
    detector = AnomalyDetector()
    
    # 1. Reset model state
    model_client.post("/admin/reset")
    
    # 2. Chaos: Inject Drift
    res = model_client.post("/chaos/inject-drift?drift=true")
    assert res.status_code == 200
    
    # 3. Gather metrics & detect anomaly
    metrics = model_client.get("/metrics").json()
    incident = detector.analyze_metrics("recommendation-service", metrics)
    assert incident is not None
    assert incident.domain == TargetDomain.ML_MODEL
    
    # 4. Orchestrator executes closed-loop recovery: Diagnosis -> Safety Check -> Remediation -> Verification
    resolved_incident = orchestrator.process_incident(incident)
    
    # Verify the orchestrator's decisions, safety approval, and verification
    assert resolved_incident.root_cause == "Concept/Feature drift detected in incoming inference requests."
    assert resolved_incident.remediation_plan["proposed_action"] == "deploy_validated_model"
    assert resolved_incident.evidence["safety_evaluation"]["approved"] is True
    assert resolved_incident.action_executed == "deploy_validated_model"
    assert resolved_incident.status == IncidentStatus.RESOLVED
    assert resolved_incident.verification_passed is True
    
    # 5. Clean up model state
    model_client.post("/admin/reset")
