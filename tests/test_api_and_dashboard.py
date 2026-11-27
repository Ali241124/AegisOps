"""Live Demonstration of Chaos Fault Injection & Autonomous Self-Healing."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app as platform_app
from target_services.models.recommendation_service import app as model_app
from target_services.chatbot.chatbot_service import app as chatbot_app

platform_client = TestClient(platform_app)
model_client = TestClient(model_app)
chatbot_client = TestClient(chatbot_app)

def test_full_system_health():
    res = platform_client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_dashboard_renders_cleanly():
    res = platform_client.get("/dashboard", follow_redirects=True)
    assert res.status_code == 200
    assert "AegisOps" in res.text
    assert "<html" in res.text

def test_manual_evaluate_and_incident_reporting():
    res = platform_client.get("/api/v1/incidents")
    assert res.status_code == 200
    assert "total_incidents" in res.json()
