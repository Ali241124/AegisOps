"""Tests verifying the Prometheus metric exporter integration."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app
from aegis_core.monitoring.metrics_exporter import (
    AEGISOPS_INCIDENTS_TOTAL,
    AEGISOPS_REMEDIATIONS_TOTAL,
    export_prometheus_metrics
)

client = TestClient(app)

def test_prometheus_metrics_endpoint():
    res = client.get("/metrics")
    assert res.status_code == 200
    assert "aegisops_" in res.text or "python_" in res.text

def test_prometheus_counter_increment():
    AEGISOPS_INCIDENTS_TOTAL.labels(domain="ML_MODEL", severity="HIGH").inc()
    AEGISOPS_REMEDIATIONS_TOTAL.labels(action="deploy_validated_model", status="SUCCESS").inc()
    
    response = export_prometheus_metrics()
    assert response.status_code == 200
    body = response.body.decode("utf-8")
    assert "aegisops_incidents_total" in body
    assert "aegisops_remediations_total" in body
