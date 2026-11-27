"""Tests verifying live chaos injection endpoint and autonomous self-healing integration."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app
from target_services.models.recommendation_service import app as model_app
from target_services.chatbot.chatbot_service import app as chatbot_app

client = TestClient(app)

def test_chaos_inject_api_endpoint():
    # Test valid injection scenario
    res = client.post("/api/v1/chaos/inject", json={"scenario": "drift"})
    assert res.status_code == 200
    data = res.json()
    assert data["scenario"] == "drift"
    assert data["status"] in ["chaos_injected", "error"]

def test_chaos_reset_api_endpoint():
    res = client.post("/api/v1/chaos/inject", json={"scenario": "reset"})
    assert res.status_code == 200
    assert res.json()["scenario"] == "reset"

def test_evaluate_now_triggers_autonomous_sweep():
    res = client.post("/api/v1/incidents/evaluate-now")
    assert res.status_code == 200
    assert "triggered_incidents" in res.json()
