"""Test suite for the Automated Runbook Playbook Generator and Incident Runbook API."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.remediation.runbook_generator import RunbookPlaybookGenerator, RemediationRunbook
from aegis_core.api.main import app

client = TestClient(app)

def test_runbook_generator_deploy_model():
    generator = RunbookPlaybookGenerator()
    runbook = generator.generate_runbook(
        incident_id="inc-test-01",
        incident_title="Recommendation Drift Detected",
        domain="ml_model",
        severity="HIGH",
        root_cause="Concept drift in feature mean (delta=0.45)",
        action_name="deploy_validated_model",
        parameters={"version": "v1.2.0-candidate", "service_url": "http://localhost:8001"},
        risk_level="LOW"
    )

    assert isinstance(runbook, RemediationRunbook)
    assert runbook.incident_id == "inc-test-01"
    assert "deploy-model" in runbook.bash_script
    assert "v1.2.0-candidate" in runbook.bash_script
    assert "requests.post" in runbook.python_script
    assert "rollback" in runbook.rollback_bash_script.lower()
    assert len(runbook.verification_steps) >= 2
    assert "health" in runbook.dry_run_command

def test_runbook_generator_switch_llm_provider():
    generator = RunbookPlaybookGenerator()
    runbook = generator.generate_runbook(
        incident_id="inc-test-02",
        incident_title="LLM Chatbot 503 Provider Outage",
        domain="llmops",
        severity="CRITICAL",
        root_cause="Upstream rate limit and 503 errors",
        action_name="switch_llm_provider",
        parameters={"provider": "secondary-claude-fast", "service_url": "http://localhost:8002"},
        risk_level="MEDIUM"
    )

    assert "switch-provider" in runbook.bash_script
    assert "secondary-claude-fast" in runbook.bash_script
    assert "requests.post" in runbook.python_script
    assert "primary-gpt-tier" in runbook.rollback_bash_script
    assert any("health" in step for step in runbook.verification_steps)

def test_runbook_to_dict_serialization():
    generator = RunbookPlaybookGenerator()
    rb = generator.generate_runbook(
        incident_id="inc-test-03",
        incident_title="Generic Service Lag",
        domain="api",
        severity="LOW",
        root_cause="Transient CPU spike",
        action_name="restart_stateless_service",
        parameters={"service_url": "http://localhost:8001"}
    )
    d = rb.to_dict()
    assert d["incident_id"] == "inc-test-03"
    assert "bash_script" in d
    assert "python_script" in d
    assert "verification_steps" in d

def test_api_runbook_endpoint_generation_and_retrieval():
    # 1. Trigger an incident
    res = client.post("/api/v1/chaos/inject", json={"scenario": "drift"})
    assert res.status_code == 200

    # 2. Get incidents list
    inc_res = client.get("/api/v1/incidents")
    assert inc_res.status_code == 200
    incidents = inc_res.json().get("incidents", [])
    assert len(incidents) > 0
    target_id = incidents[0]["id"]

    # 3. Request runbook for this incident
    rb_res = client.get(f"/api/v1/incidents/{target_id}/runbook")
    assert rb_res.status_code == 200
    rb_data = rb_res.json()
    assert rb_data["incident_id"] == target_id
    assert "bash_script" in rb_data
    assert "python_script" in rb_data
    assert len(rb_data["verification_steps"]) > 0
