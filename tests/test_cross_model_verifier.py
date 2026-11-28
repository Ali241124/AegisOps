"""Unit tests for Cross-Model Regression Verification."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app
from aegis_core.verification.cross_model_verifier import CrossModelFleetVerifier


@pytest.fixture
def client():
    return TestClient(app)


def test_cross_model_verifier_direct():
    """Directly verifies the fleet verifier inspects multiple models."""
    verifier = CrossModelFleetVerifier()
    report = verifier.verify_fleet_health(source_incident_id="INC-TEST-1")

    assert "overall_healthy" in report
    assert report["overall_healthy"] is True
    assert report["total_services_tested"] >= 3
    assert report["services_passed"] == report["total_services_tested"]
    assert len(report["details"]) >= 3


def test_cross_model_status_api(client):
    """Verifies the GET endpoint for cross-model regression audit."""
    res = client.get("/api/v1/verification/cross-model-status")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["overall_healthy"] is True
    assert "fleet_report" in data
    assert data["fleet_report"]["total_services_tested"] >= 3
