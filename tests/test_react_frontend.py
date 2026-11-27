"""Verify that React production bundle is built and served at / and /dashboard."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app

client = TestClient(app)

def test_react_spa_root_serves_cleanly():
    res = client.get("/")
    assert res.status_code == 200
    assert '<div id="root"></div>' in res.text
    assert "AegisOps" in res.text

def test_react_dashboard_route_serves_cleanly():
    res = client.get("/dashboard")
    assert res.status_code == 200
    assert '<div id="root"></div>' in res.text

def test_all_15_screens_rendered_under_screens_route():
    screens = [
        "overview.html",
        "infrastructure.html",
        "incidents.html",
        "investigation.html",
        "orchestration.html",
        "remediation.html",
        "ml_monitoring.html",
        "llm_observability.html",
        "pipeline.html",
        "chaos.html",
        "memory.html",
        "experiments.html",
        "audit_security.html",
        "integrations.html",
        "settings.html"
    ]
    for s in screens:
        res = client.get(f"/screens/{s}")
        assert res.status_code == 200, f"/screens/{s} returned {res.status_code}"
        assert "AegisOps" in res.text
