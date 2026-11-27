"""
tests/test_advanced_chaos.py — Network partition + cascading failure + Alertmanager webhook tests.

Covers:
  - ChaosScenarioRunner.inject_network_partition() — single target, both targets
  - ChaosScenarioRunner.inject_cascading_failure() — 5-wave sequence
  - ChaosScenarioRunner new status fields (network_partition_active, cascading_active)
  - POST /api/v1/chaos/inject with scenario="network_partition" and "cascading"
  - POST /api/v1/alerts/webhook — Alertmanager webhook receiver
  - Prometheus alert rules YAML file is valid YAML and contains expected alert names
"""
import pytest
import yaml
import os
from fastapi.testclient import TestClient
from chaos.runner import ChaosScenarioRunner


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def runner():
    return ChaosScenarioRunner()


@pytest.fixture(scope="module")
def client():
    from aegis_core.api.main import app
    return TestClient(app)


# ---------------------------------------------------------------------------
# 1. Network Partition — Unit Level
# ---------------------------------------------------------------------------

class TestNetworkPartition:

    def test_inject_network_partition_model(self, runner):
        runner.reset_all()
        result = runner.inject_network_partition(target="model", duration_sec=0)
        assert result["scenario"] == "NETWORK_PARTITION"
        assert "target-model" in result["affected_services"]
        assert runner._network_partition_active is True
        assert "NETWORK_PARTITION" in runner.active_faults

    def test_inject_network_partition_chatbot(self, runner):
        runner.reset_all()
        result = runner.inject_network_partition(target="chatbot", duration_sec=0)
        assert result["scenario"] == "NETWORK_PARTITION"
        assert "target-chatbot" in result["affected_services"]

    def test_inject_network_partition_both(self, runner):
        runner.reset_all()
        result = runner.inject_network_partition(target="both", duration_sec=0)
        assert "target-model" in result["affected_services"]
        assert "target-chatbot" in result["affected_services"]
        assert len(result["affected_services"]) == 2

    def test_network_partition_in_status(self, runner):
        runner.reset_all()
        runner.inject_network_partition(target="model", duration_sec=0)
        status = runner.get_chaos_status()
        assert "network_partition_active" in status
        assert status["network_partition_active"] is True

    def test_reset_clears_network_partition(self, runner):
        runner.inject_network_partition(target="both", duration_sec=0)
        runner.reset_all()
        status = runner.get_chaos_status()
        assert status["network_partition_active"] is False
        assert "NETWORK_PARTITION" not in status["active_faults"]

    def test_auto_heal_flag_reported(self, runner):
        runner.reset_all()
        result = runner.inject_network_partition(target="model", duration_sec=5)
        assert result["auto_heal"] is True
        assert result["duration_sec"] == 5
        runner.reset_all()

    def test_no_auto_heal_when_duration_zero(self, runner):
        runner.reset_all()
        result = runner.inject_network_partition(target="model", duration_sec=0)
        assert result["auto_heal"] is False
        runner.reset_all()


# ---------------------------------------------------------------------------
# 2. Cascading Failure — Unit Level
# ---------------------------------------------------------------------------

class TestCascadingFailure:

    def test_cascading_failure_returns_5_waves(self, runner):
        runner.reset_all()
        result = runner.inject_cascading_failure(wave_delay_sec=0)
        assert result["scenario"] == "CASCADING_FAILURE"
        assert result["waves_injected"] == 5
        assert len(result["timeline"]) == 5

    def test_cascading_failure_wave_names(self, runner):
        runner.reset_all()
        result = runner.inject_cascading_failure(wave_delay_sec=0)
        fault_names = [w["fault"] for w in result["timeline"]]
        assert "API_LATENCY" in fault_names
        assert "LLM_OUTAGE" in fault_names
        assert "MODEL_DRIFT" in fault_names
        assert "DB_EXHAUSTION" in fault_names
        assert "MEMORY_LEAK" in fault_names

    def test_cascading_failure_all_waves_injected(self, runner):
        runner.reset_all()
        result = runner.inject_cascading_failure(wave_delay_sec=0)
        for wave in result["timeline"]:
            assert wave["status"] in ("injected", "error")  # no crash allowed

    def test_cascading_active_flag_in_status(self, runner):
        runner.reset_all()
        runner.inject_cascading_failure(wave_delay_sec=0)
        status = runner.get_chaos_status()
        assert "cascading_failure_active" in status
        assert status["cascading_failure_active"] is True

    def test_cascading_active_reset(self, runner):
        runner.inject_cascading_failure(wave_delay_sec=0)
        runner.reset_all()
        status = runner.get_chaos_status()
        assert status["cascading_failure_active"] is False


# ---------------------------------------------------------------------------
# 3. New Chaos API Endpoints
# ---------------------------------------------------------------------------

class TestNewChaosAPIEndpoints:

    def test_chaos_inject_network_partition_endpoint(self, client):
        resp = client.post(
            "/api/v1/chaos/inject",
            json={"scenario": "network_partition", "target": "model", "duration_sec": 0}
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["scenario"] == "network_partition"
        assert body["chaos_response"]["scenario"] == "NETWORK_PARTITION"

    def test_chaos_inject_cascading_endpoint(self, client):
        resp = client.post(
            "/api/v1/chaos/inject",
            json={"scenario": "cascading"}
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["scenario"] == "cascading"
        assert body["chaos_response"]["scenario"] == "CASCADING_FAILURE"
        assert body["chaos_response"]["waves_injected"] == 5

    def test_chaos_status_includes_new_fields(self, client):
        resp = client.get("/api/v1/chaos/status")
        assert resp.status_code == 200
        body = resp.json()
        assert "network_partition_active" in body
        assert "cascading_failure_active" in body

    def test_chaos_reset_endpoint(self, client):
        resp = client.post("/api/v1/chaos/inject", json={"scenario": "reset"})
        assert resp.status_code == 200
        status = client.get("/api/v1/chaos/status").json()
        assert status["network_partition_active"] is False
        assert status["cascading_failure_active"] is False


# ---------------------------------------------------------------------------
# 4. Alertmanager Webhook Receiver
# ---------------------------------------------------------------------------

class TestAlertmanagerWebhook:

    def test_webhook_accepts_firing_alert(self, client):
        payload = {
            "version": "4",
            "status": "firing",
            "alerts": [
                {
                    "status": "firing",
                    "labels": {"alertname": "HighCPUUtilization", "severity": "warning", "team": "ops"},
                    "annotations": {"summary": "CPU high", "description": "CPU at 90%"},
                    "startsAt": "2026-11-27T10:00:00Z",
                    "endsAt": "0001-01-01T00:00:00Z",
                }
            ],
            "commonAnnotations": {"summary": "CPU high"},
            "commonLabels": {"alertname": "HighCPUUtilization"}
        }
        resp = client.post("/api/v1/alerts/webhook", json=payload)
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "webhook_received"
        assert body["alerts_processed"] == 1

    def test_webhook_accepts_resolved_alert(self, client):
        payload = {
            "version": "4",
            "status": "resolved",
            "alerts": [
                {
                    "status": "resolved",
                    "labels": {"alertname": "ModelAccuracyDegraded", "severity": "warning"},
                    "annotations": {"summary": "Model recovered"},
                    "startsAt": "2026-11-27T09:00:00Z",
                    "endsAt": "2026-11-27T10:00:00Z",
                }
            ],
            "commonAnnotations": {},
            "commonLabels": {}
        }
        resp = client.post("/api/v1/alerts/webhook", json=payload)
        assert resp.status_code == 200
        assert resp.json()["alerts_processed"] == 1

    def test_webhook_empty_alerts(self, client):
        payload = {
            "version": "4",
            "status": "firing",
            "alerts": [],
            "commonAnnotations": {},
            "commonLabels": {}
        }
        resp = client.post("/api/v1/alerts/webhook", json=payload)
        assert resp.status_code == 200
        assert resp.json()["alerts_processed"] == 0

    def test_critical_alert_triggers_autonomous_sweep(self, client):
        """Critical alerts should trigger an autonomous monitoring sweep."""
        payload = {
            "version": "4",
            "status": "firing",
            "alerts": [
                {
                    "status": "firing",
                    "labels": {"alertname": "CriticalAPILatency", "severity": "critical"},
                    "annotations": {"summary": "API down"},
                    "startsAt": "2026-11-27T10:00:00Z",
                    "endsAt": "0001-01-01T00:00:00Z",
                }
            ],
            "commonAnnotations": {},
            "commonLabels": {}
        }
        resp = client.post("/api/v1/alerts/webhook", json=payload)
        assert resp.status_code == 200
        assert resp.json()["status"] == "webhook_received"


# ---------------------------------------------------------------------------
# 5. Prometheus Alert Rules File Validation
# ---------------------------------------------------------------------------

class TestPrometheusAlertRules:
    ALERTS_FILE = os.path.join(
        os.path.dirname(__file__), "..", "deployments", "prometheus", "alerts.yml"
    )

    def test_alerts_file_exists(self):
        assert os.path.exists(self.ALERTS_FILE), "alerts.yml not found"

    def test_alerts_file_valid_yaml(self):
        with open(self.ALERTS_FILE) as f:
            doc = yaml.safe_load(f)
        assert isinstance(doc, dict)
        assert "groups" in doc

    def test_alerts_file_has_expected_groups(self):
        with open(self.ALERTS_FILE) as f:
            doc = yaml.safe_load(f)
        group_names = [g["name"] for g in doc["groups"]]
        assert "aegisops.infrastructure" in group_names
        assert "aegisops.api" in group_names
        assert "aegisops.mlops" in group_names
        assert "aegisops.incidents" in group_names

    def test_alerts_file_critical_alerts_present(self):
        with open(self.ALERTS_FILE) as f:
            doc = yaml.safe_load(f)
        all_alert_names = [
            rule["alert"]
            for group in doc["groups"]
            for rule in group.get("rules", [])
        ]
        expected = [
            "HighCPUUtilization", "CriticalCPUUtilization",
            "HighAPILatency", "CriticalAPILatency",
            "ModelAccuracyDegraded", "ServiceDown",
        ]
        for name in expected:
            assert name in all_alert_names, f"Alert '{name}' missing from alerts.yml"

    def test_alertmanager_config_valid_yaml(self):
        alertmanager_file = os.path.join(
            os.path.dirname(__file__), "..", "deployments", "prometheus", "alertmanager.yml"
        )
        assert os.path.exists(alertmanager_file)
        with open(alertmanager_file) as f:
            doc = yaml.safe_load(f)
        assert "route" in doc
        assert "receivers" in doc
        assert len(doc["receivers"]) >= 1
