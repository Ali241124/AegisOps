"""Tests for Database persistence and WebSocket real-time telemetry streaming."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app
from aegis_core.db.models import SessionLocal, IncidentModel, AuditEventModel

client = TestClient(app)

def test_database_initialization_and_table_creation():
    db = SessionLocal()
    try:
        # Create a sample test incident model
        test_inc = IncidentModel(
            id="TEST-INC-999",
            title="Database Integration Test Incident",
            description="Testing persistent database commit",
            domain="API",
            severity="LOW",
            status="RESOLVED",
            evidence_json='{"status": "ok"}',
            root_cause="Test verification",
            remediation_plan_json='{"action": "restart"}',
            action_executed="restart",
            verification_passed=True
        )
        db.merge(test_inc)
        db.commit()

        # Retrieve and verify
        retrieved = db.query(IncidentModel).filter_by(id="TEST-INC-999").first()
        assert retrieved is not None
        assert retrieved.title == "Database Integration Test Incident"
        assert retrieved.to_dict()["evidence"]["status"] == "ok"
    finally:
        db.close()

def test_websocket_telemetry_connection():
    with client.websocket_connect("/ws/telemetry") as websocket:
        websocket.send_text("ping")
        data = websocket.receive_text()
        assert data == "pong"
