"""
tests/test_notifications_and_streaming.py — Tests for Slack/PagerDuty notification configuration,
streaming LLM diagnostics, and executive Markdown incident report export.
"""
import json
import pytest
from fastapi.testclient import TestClient

@pytest.fixture(scope="module")
def client():
    from aegis_core.api.main import app
    return TestClient(app)

class TestNotificationIntegrationEndpoints:

    def test_get_notifications_status(self, client):
        resp = client.get("/api/v1/notifications/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "slack_configured" in data
        assert "pagerduty_configured" in data
        assert "webhook_configured" in data
        assert "total_dispatches" in data

    def test_configure_notifications_channels(self, client):
        resp = client.post(
            "/api/v1/notifications/configure",
            json={
                "slack_webhook_url": "https://hooks.slack.com/services/TEST/TOKEN",
                "pagerduty_routing_key": "pd-test-routing-key-123",
                "generic_webhook_url": "https://siem.internal/api/v1/alerts"
            }
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "configured"
        assert data["current"]["slack_configured"] is True
        assert data["current"]["pagerduty_configured"] is True
        assert data["current"]["webhook_configured"] is True

    def test_get_notifications_history(self, client):
        resp = client.get("/api/v1/notifications/history?limit=10")
        assert resp.status_code == 200
        data = resp.json()
        assert "total_dispatches" in data
        assert "history" in data
        assert isinstance(data["history"], list)

class TestStreamingLLMAndIncidentExport:

    def test_streaming_llm_explanation_endpoint(self, client):
        resp = client.post(
            "/api/v1/llm/explain/stream",
            json={"prompt": "Drift detected on recommendation service with high severity"}
        )
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers["content-type"]
        text = resp.text
        assert "data:" in text
        assert "[DONE]" in text
        # Verify chunks contain JSON
        lines = [line for line in text.splitlines() if line.startswith("data: ") and not line.endswith("[DONE]")]
        assert len(lines) > 0
        parsed = json.loads(lines[0].replace("data: ", ""))
        assert "chunk" in parsed

    def test_export_incidents_markdown(self, client):
        resp = client.get("/api/v1/incidents/export/markdown")
        assert resp.status_code == 200
        data = resp.json()
        assert "markdown" in data
        md = data["markdown"]
        assert "# AegisOps Executive Incident & Post-Mortem Report" in md
        assert "Summary of Active & Remediated Incidents" in md

class TestCLINewCommands:

    def test_cli_notifications_and_export(self):
        from aegis_core.cli.main import AegisShell, AegisAPIClient
        client = AegisAPIClient()
        shell = AegisShell(client=client)
        # Ensure commands execute cleanly without exception
        shell.do_notifications("")
        shell.do_export("")
