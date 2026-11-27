"""Comprehensive test suite verifying that every single screen and route renders 200 OK without any 404s."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.api.main import app

client = TestClient(app)

SCREENS = [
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

FRIENDLY_ALIASES = [
    "overview",
    "operations-overview",
    "infrastructure",
    "infrastructure-monitoring",
    "incidents",
    "incident-management",
    "investigation",
    "ai-investigation",
    "remediation",
    "autonomous-remediation",
    "orchestration",
    "agent-orchestration",
    "ml-monitoring",
    "llm-observability",
    "pipeline",
    "data-pipeline",
    "chaos",
    "chaos-engineering",
    "memory",
    "incident-intelligence",
    "experiments",
    "audit",
    "audit-security",
    "integrations",
    "settings"
]

@pytest.mark.parametrize("screen", SCREENS)
def test_screens_path_200_ok(screen):
    res = client.get(f"/screens/{screen}")
    assert res.status_code == 200, f"/screens/{screen} returned {res.status_code}"
    assert "AegisOps" in res.text

@pytest.mark.parametrize("alias", FRIENDLY_ALIASES)
def test_friendly_aliases_200_ok(alias):
    res = client.get(f"/{alias}")
    assert res.status_code == 200, f"/{alias} returned {res.status_code}"
    assert "AegisOps" in res.text
