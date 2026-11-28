"""
tests/test_llm_client.py — Multi-provider LLM client test suite.

Covers:
  - Provider availability detection
  - Fallback chain construction (auto vs pinned)
  - Deterministic fallback always produces valid output
  - Fallback triggered when providers unavailable
  - LLMResponse dataclass structure
  - provider_status endpoint
  - llm/explain endpoint
  - Keyword-based deterministic routing (domain-specific explanations)
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_client():
    from aegis_core.api.main import app
    return TestClient(app)


# ---------------------------------------------------------------------------
# 1. LLMClient Core Tests
# ---------------------------------------------------------------------------

class TestLLMClientCore:

    def test_default_chain_is_auto(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient()
        assert c._pinned == "auto"
        # auto chain: gemini → openai → anthropic → ollama
        assert c._chain == ["gemini", "openai", "anthropic", "ollama"]

    def test_pinned_to_ollama(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        assert c._chain == ["ollama"]

    def test_pinned_to_gemini(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="gemini")
        assert c._chain == ["gemini"]

    def test_unknown_provider_falls_back_to_ollama_chain(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="unknown-llm")
        assert c._chain == ["ollama"]

    def test_provider_status_returns_dict(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient()
        status = c.get_provider_status()
        assert set(status.keys()) == {"gemini", "openai", "anthropic", "ollama"}
        for name, info in status.items():
            assert "available" in info
            assert "sdk_installed" in info
            assert "api_key_set" in info

    def test_ollama_always_in_provider_status(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient()
        status = c.get_provider_status()
        assert "ollama" in status


# ---------------------------------------------------------------------------
# 2. Deterministic Fallback
# ---------------------------------------------------------------------------

class TestDeterministicFallback:

    def _fallback(self, prompt: str) -> str:
        from aegis_core.llm.client import LLMClient
        return LLMClient()._deterministic_fallback(prompt)

    def test_ml_model_domain(self):
        result = self._fallback("Domain: ML_MODEL severity: HIGH drift detected")
        assert "drift" in result.lower() or "model" in result.lower()

    def test_llmops_domain(self):
        result = self._fallback("Domain: LLMOPS provider outage chatbot failure")
        assert "provider" in result.lower() or "llm" in result.lower()

    def test_cpu_latency_domain(self):
        result = self._fallback("cpu usage high latency spike detected")
        assert "latency" in result.lower() or "resource" in result.lower()

    def test_db_domain(self):
        result = self._fallback("database connection pool exhausted")
        assert "connection" in result.lower() or "database" in result.lower()

    def test_network_partition(self):
        result = self._fallback("network partition detected inter-service failure")
        assert "network" in result.lower() or "partition" in result.lower()

    def test_generic_fallback(self):
        result = self._fallback("something unusual happened in the system")
        assert len(result) > 20  # Always returns non-empty text


# ---------------------------------------------------------------------------
# 3. LLM Response When All Providers Fail
# ---------------------------------------------------------------------------

class TestFallbackWhenAllFail:

    def test_deterministic_used_when_ollama_fails(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        # Patch the Ollama provider to raise an exception
        with patch.object(c._providers["ollama"], "call", side_effect=ConnectionError("no ollama")):
            result = c.call("Analyze: ML_MODEL drift detected")
        assert result.provider == "deterministic"
        assert result.mode == "deterministic_expert_rules"
        assert len(result.summary) > 10
        assert "ollama:failed" in " ".join(result.attempts)

    def test_response_has_all_fields(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        with patch.object(c._providers["ollama"], "call", side_effect=Exception("fail")):
            result = c.call("test prompt")
        d = result.to_dict()
        for key in ("summary", "mode", "provider", "model", "latency_ms", "tokens_used", "attempts"):
            assert key in d

    def test_latency_ms_is_positive(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        with patch.object(c._providers["ollama"], "call", side_effect=Exception("fail")):
            result = c.call("test prompt")
        assert result.latency_ms >= 0

    def test_fallback_reason_recorded(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        with patch.object(c._providers["ollama"], "call", side_effect=ValueError("bad")):
            result = c.call("test prompt")
        assert result.fallback_reason is not None
        assert "ollama" in result.fallback_reason


# ---------------------------------------------------------------------------
# 4. Successful Provider Mock
# ---------------------------------------------------------------------------

class TestSuccessfulProvider:

    def test_ollama_success_path(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        with patch.object(c._providers["ollama"], "call", return_value="Root cause identified."):
            result = c.call("What happened?")
        assert result.provider == "ollama"
        assert result.summary == "Root cause identified."
        assert result.mode.startswith("ollama_")

    def test_gemini_success_bypasses_others(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="gemini")
        with patch.object(c._providers["gemini"], "available", return_value=True):
            with patch.object(c._providers["gemini"], "call", return_value="Gemini says: drift."):
                result = c.call("Analyze drift")
        assert result.provider == "gemini"
        assert result.mode == "cloud_gemini"


# ---------------------------------------------------------------------------
# 5. generate_incident_explanation integration
# ---------------------------------------------------------------------------

class TestGenerateIncidentExplanation:

    def test_returns_summary_key(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        with patch.object(c._providers["ollama"], "call", side_effect=Exception("no ollama")):
            result = c.generate_incident_explanation(
                domain="ML_MODEL",
                severity="HIGH",
                metrics={"feature_mean": 0.72, "baseline_feature_mean": 0.5},
                triggers=["model_drift_detected"],
            )
        assert "summary" in result
        assert "mode" in result
        assert "provider" in result

    def test_similar_incidents_included_in_prompt(self):
        from aegis_core.llm.client import LLMClient
        c = LLMClient(provider="ollama")
        captured_prompt = []

        def capture(prompt, max_tokens=256):
            captured_prompt.append(prompt)
            return "ok"

        with patch.object(c._providers["ollama"], "call", side_effect=capture):
            c.generate_incident_explanation(
                domain="ML_MODEL",
                severity="MEDIUM",
                metrics={},
                triggers=["drift"],
                similar_incidents=[{"id": "INC-001", "root_cause": "drift", "action_executed": "redeploy"}],
            )
        assert len(captured_prompt) == 1
        assert "INC-001" in captured_prompt[0]


# ---------------------------------------------------------------------------
# 6. API Endpoints
# ---------------------------------------------------------------------------

class TestLLMAPIEndpoints:

    def test_llm_providers_endpoint(self):
        client = get_client()
        resp = client.get("/api/v1/llm/providers")
        assert resp.status_code == 200
        body = resp.json()
        assert "providers" in body
        assert "active_provider_chain" in body
        assert "pinned_provider" in body
        assert "ollama" in body["providers"]

    def test_llm_explain_endpoint_deterministic(self):
        client = get_client()
        resp = client.post(
            "/api/v1/llm/explain",
            json={"prompt": "ML_MODEL drift detected high severity", "max_tokens": 128}
        )
        assert resp.status_code == 200
        body = resp.json()
        assert "summary" in body
        assert "provider" in body
        assert len(body["summary"]) > 5

    def test_llm_explain_endpoint_default_tokens(self):
        client = get_client()
        resp = client.post(
            "/api/v1/llm/explain",
            json={"prompt": "Database connection pool exhausted"}
        )
        assert resp.status_code == 200
        assert resp.json()["provider"] in ("deterministic", "ollama", "gemini", "openai", "anthropic")
