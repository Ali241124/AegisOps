"""Unit and integration tests for new AegisOps features:
- Interactive Incident AI Copilot & Terminal endpoint
- Two-way Interactive Webhook / Slack approval workflow
- Real-time Server-Sent Events (SSE) telemetry stream
"""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app
from aegis_core.db.models import SessionLocal, IncidentModel


@pytest.fixture
def client():
    return TestClient(app)


def test_copilot_chat_endpoint(client):
    """Verifies that the SRE copilot answers technical questions with context."""
    res = client.post(
        "/api/v1/copilot/chat",
        json={"message": "Explain how we handle inference latency spikes and model drift"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert "reply" in data
    assert len(data["reply"]) > 10
    assert "provider" in data


def test_two_way_approval_workflow(client):
    """Verifies two-way approval from interactive Slack button or Webhook."""
    # Seed an incident in DB awaiting approval
    with SessionLocal() as session:
        inc = IncidentModel(
            id="INC-SLACK-99",
            domain="MACHINE_LEARNING",
            title="Drift detected on recommendation model",
            description="Testing two-way approval",
            severity="CRITICAL",
            status="DETECTED",
            verification_passed=False
        )
        session.merge(inc)
        session.commit()

    # Approve action via two-way endpoint
    res = client.post(
        "/api/v1/incidents/approve-action",
        json={
            "incident_id": "INC-SLACK-99",
            "action": "approve",
            "reviewer": "slack-user-alice",
            "reason": "Verified safe to rollback"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "approved_and_executed"

    # Verify DB updated
    with SessionLocal() as session:
        updated = session.query(IncidentModel).filter(IncidentModel.id == "INC-SLACK-99").first()
        assert updated.status == "REMEDIATED"
        assert updated.verification_passed is True
        assert "Approved by slack-user-alice" in updated.action_executed


def test_two_way_reject_workflow(client):
    """Verifies rejecting remediation via two-way webhook."""
    with SessionLocal() as session:
        inc = IncidentModel(
            id="INC-SLACK-98",
            domain="INFRASTRUCTURE",
            title="Memory leak warning",
            description="Testing two-way rejection",
            severity="HIGH",
            status="DETECTED",
            verification_passed=False
        )
        session.merge(inc)
        session.commit()

    res = client.post(
        "/api/v1/incidents/approve-action",
        json={
            "incident_id": "INC-SLACK-98",
            "action": "reject",
            "reviewer": "slack-user-bob"
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "rejected"


def test_sse_telemetry_stream(client):
    """Verifies Server-Sent Events (SSE) telemetry streaming headers."""
    with client.stream("GET", "/api/v1/stream/telemetry") as res:
        assert res.status_code == 200
        assert "text/event-stream" in res.headers["content-type"]
        for line in res.iter_lines():
            if line.startswith("data: "):
                assert "health" in line
                break
