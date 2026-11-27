"""Test suite for expanded Chaos Engineering Fault Injection suite."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app
from chaos.runner import ChaosScenarioRunner

client = TestClient(app)

def test_chaos_scenario_runner_initial_status():
    runner = ChaosScenarioRunner()
    status = runner.get_chaos_status()
    assert "active_faults" in status
    assert isinstance(status["active_faults"], list)

def test_chaos_scenario_runner_memory_leak():
    runner = ChaosScenarioRunner()
    result = runner.inject_memory_leak(allocation_mb=256)
    assert result["scenario"] == "MEMORY_LEAK_SPIKE"
    assert result["allocated_mb"] == 256
    status = runner.get_chaos_status()
    assert "MEMORY_LEAK_SPIKE" in status["active_faults"]
    runner.reset_all()

def test_chaos_scenario_runner_db_exhaustion():
    runner = ChaosScenarioRunner()
    result = runner.inject_db_connection_exhaustion()
    assert result["scenario"] == "DB_CONNECTION_EXHAUSTION"
    status = runner.get_chaos_status()
    assert "DB_CONNECTION_EXHAUSTION" in status["active_faults"]
    runner.reset_all()

def test_api_chaos_status_endpoint():
    res = client.get("/api/v1/chaos/status")
    assert res.status_code == 200
    data = res.json()
    assert "active_faults" in data

def test_api_chaos_inject_memory_leak():
    res = client.post("/api/v1/chaos/inject", json={"scenario": "memory_leak"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "chaos_injected"
    assert data["scenario"] == "memory_leak"

def test_api_chaos_inject_db_exhaustion():
    res = client.post("/api/v1/chaos/inject", json={"scenario": "db_exhaustion"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "chaos_injected"
    assert data["scenario"] == "db_exhaustion"

def test_api_chaos_reset():
    res = client.post("/api/v1/chaos/inject", json={"scenario": "reset"})
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "chaos_injected"
    assert data["scenario"] == "reset"
