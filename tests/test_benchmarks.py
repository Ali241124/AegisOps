"""Test suite for AegisOps Comparative Benchmarks Engine."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app

client = TestClient(app)

def test_latest_benchmark_metrics_endpoint():
    res = client.get("/api/v1/benchmarks/latest")
    assert res.status_code == 200
    data = res.json()
    assert "aegisops" in data
    assert "baseline_traditional" in data
    assert "improvement" in data
    assert data["aegisops"]["autonomous_resolution"] is True
    assert data["baseline_traditional"]["autonomous_resolution"] is False
    assert data["improvement"]["mttr_reduction_pct"] > 80.0

def test_trigger_benchmark_suite_endpoint():
    res = client.post("/api/v1/benchmarks/run?trials=1")
    assert res.status_code == 200
    data = res.json()
    assert data["total_trials"] == 3  # 3 scenarios * 1 trial
    assert data["aegisops"]["root_cause_accuracy_pct"] == 100.0
