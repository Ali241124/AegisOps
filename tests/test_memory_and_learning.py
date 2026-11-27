"""Test Suite for Incident Semantic Memory, LLM Reasoning, and Self-Improving Remediation."""
import pytest
from aegis_core.memory.store import IncidentMemoryStore
from aegis_core.llm.client import LLMClient
from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator
from aegis_core.core.schema import IncidentRecord, IncidentStatus, TargetDomain, IncidentSeverity
from target_services.models.recommendation_service import app as model_app, deploy_model

def test_incident_memory_store_semantic_matching():
    store = IncidentMemoryStore()
    
    # 1. Store previous ML incident
    store.record_incident({
        "id": "INC-HISTORICAL-01",
        "domain": "ML_MODEL",
        "title": "Severe recommendation drift",
        "description": "User feature mean shifted from 0.5 to 1.8",
        "root_cause": "Feature drift after marketing campaign",
        "action_executed": "deploy_validated_model",
        "verification_passed": True
    })

    # 2. Query with similar symptom text
    matches = store.find_similar("ML model recommendation drift feature shift", domain="ML_MODEL", top_k=1)
    assert len(matches) == 1
    assert matches[0]["id"] == "INC-HISTORICAL-01"
    assert matches[0]["action_executed"] == "deploy_validated_model"

def test_llm_client_fallback_explanation():
    client = LLMClient(provider="mock")
    explanation = client.generate_incident_explanation(
        domain="ML_MODEL",
        severity="HIGH",
        metrics={"feature_mean": 1.75, "baseline_feature_mean": 0.5},
        triggers=["ML feature drift detected"]
    )
    assert "summary" in explanation
    assert "Feature distribution drift" in explanation["summary"]
    assert explanation["mode"] == "deterministic_expert_rules"

def test_orchestrator_closed_loop_memory_learning():
    memory = IncidentMemoryStore()
    
    def mock_dispatch(action, params):
        return {"success": True, "action": action}

    def mock_metrics():
        return {"feature_mean": 0.50, "baseline_feature_mean": 0.50, "error_rate": 0.0}

    orchestrator = IncidentSupervisorOrchestrator(
        execution_dispatcher=mock_dispatch,
        verification_fetcher=mock_metrics,
        memory_store=memory
    )

    # First incident: No prior memory
    incident_1 = IncidentRecord(
        title="ML Drift on Recommendation",
        description="Feature drift observed in cluster",
        domain=TargetDomain.ML_MODEL,
        severity=IncidentSeverity.HIGH,
        evidence={"metrics_snapshot": {"feature_mean": 1.8}, "triggers": ["drift"]}
    )
    res_1 = orchestrator.process_incident(incident_1)
    assert res_1.status == IncidentStatus.RESOLVED
    assert len(memory.incidents) == 1

    # Second incident: Now memory contains previous successful fix
    incident_2 = IncidentRecord(
        title="ML Drift recurrent event",
        description="Feature drift observed again",
        domain=TargetDomain.ML_MODEL,
        severity=IncidentSeverity.HIGH,
        evidence={"metrics_snapshot": {"feature_mean": 1.85}, "triggers": ["drift"]}
    )
    res_2 = orchestrator.process_incident(incident_2)
    assert res_2.status == IncidentStatus.RESOLVED
    # Memory informed the root cause diagnosis
    assert "Recalled verified solution" in res_2.root_cause
