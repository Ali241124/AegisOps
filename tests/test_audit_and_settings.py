"""Tests for Security Audit Logging and Runtime Policy Settings."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app

client = TestClient(app)

def test_audit_logs_endpoint():
    res = client.get("/api/v1/audit/logs")
    assert res.status_code == 200
    data = res.json()
    assert "total_events" in data
    assert "logs" in data

def test_get_and_update_settings():
    # 1. Get current settings
    res = client.get("/api/v1/settings")
    assert res.status_code == 200
    initial = res.json()
    assert "enable_autonomous_remediation" in initial

    # 2. Update settings dynamically
    update_payload = {
        "enable_autonomous_remediation": True,
        "require_human_approval_high_risk": True,
        "max_remediation_retries": 3
    }
    res = client.post("/api/v1/settings", json=update_payload)
    assert res.status_code == 200
    updated = res.json()
    assert updated["status"] == "settings_updated"
    assert updated["current"]["max_remediation_retries"] == 3

    # 3. Confirm audit log recorded the configuration change
    audit_res = client.get("/api/v1/audit/logs")
    logs = audit_res.json()["logs"]
    assert any(log["event_type"] == "CONFIGURATION_CHANGE" for log in logs)
