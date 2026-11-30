"""Multi-Provider LLM Client for AegisOps.

Provider priority chain (first available wins):
  1. Google Gemini  — via GEMINI_API_KEY env var
  2. OpenAI         — via OPENAI_API_KEY env var
  3. Anthropic      — via ANTHROPIC_API_KEY env var
  4. Ollama         — local HTTP (qwen2.5 by default)
  5. Deterministic  — zero-dependency rule engine (always available)

Each provider is tried in order; on failure/timeout the next is used.
LLM_PROVIDER env var can pin a specific provider: gemini|openai|anthropic|ollama|auto (default: auto).
"""
from __future__ import annotations
import os
import time
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
import requests

from aegis_core.core.config import settings


class _MockProvider:
    NAME = "mock"
    def available(self) -> bool:
        return True
    def call(self, prompt: str, max_tokens: int = 256) -> str:
        return ("Feature distribution drift detected in production inference requests, "
                "causing prediction quality degradation. "
                "Recommended: Deploy validated model artifact and monitor accuracy recovery.")


# ---------------------------------------------------------------------------
# Provider availability checks (import-time, cached)
# ---------------------------------------------------------------------------

try:
    import google.generativeai as _genai
    GEMINI_SDK_AVAILABLE = True
except ImportError:
    GEMINI_SDK_AVAILABLE = False

try:
    import openai as _openai_mod
    OPENAI_SDK_AVAILABLE = True
except ImportError:
    OPENAI_SDK_AVAILABLE = False

try:
    import anthropic as _anthropic_mod
    ANTHROPIC_SDK_AVAILABLE = True
except ImportError:
    ANTHROPIC_SDK_AVAILABLE = False


# ---------------------------------------------------------------------------
# Provider result type
# ---------------------------------------------------------------------------

@dataclass
class LLMResponse:
    summary: str
    mode: str
    provider: str
    model: str
    latency_ms: float
    tokens_used: int = 0
    fallback_reason: Optional[str] = None
    attempts: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "summary": self.summary,
            "mode": self.mode,
            "provider": self.provider,
            "model": self.model,
            "latency_ms": round(self.latency_ms, 2),
            "tokens_used": self.tokens_used,
            "fallback_reason": self.fallback_reason,
            "attempts": self.attempts,
        }


# ---------------------------------------------------------------------------
# Individual provider implementations
# ---------------------------------------------------------------------------

class _GeminiProvider:
    NAME = "gemini"
    DEFAULT_MODEL = "gemini-2.0-flash"

    def __init__(self):
        self.api_key = os.environ.get("GEMINI_API_KEY", "")
        self.model_name = os.environ.get("GEMINI_MODEL", self.DEFAULT_MODEL)

    def available(self) -> bool:
        return bool(self.api_key) and GEMINI_SDK_AVAILABLE

    def call(self, prompt: str, max_tokens: int = 256) -> str:
        _genai.configure(api_key=self.api_key)
        model = _genai.GenerativeModel(self.model_name)
        response = model.generate_content(
            prompt,
            generation_config=_genai.types.GenerationConfig(
                max_output_tokens=max_tokens,
                temperature=0.2,
            ),
        )
        return response.text.strip()


class _OpenAIProvider:
    NAME = "openai"
    DEFAULT_MODEL = "gpt-4o-mini"

    def __init__(self):
        self.api_key = os.environ.get("OPENAI_API_KEY", "")
        self.base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model_name = os.environ.get("OPENAI_MODEL", self.DEFAULT_MODEL)

    def available(self) -> bool:
        return bool(self.api_key) and OPENAI_SDK_AVAILABLE

    def call(self, prompt: str, max_tokens: int = 256) -> str:
        client = _openai_mod.OpenAI(api_key=self.api_key, base_url=self.base_url)
        resp = client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": "You are AegisOps, an AI SRE platform."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()


class _AnthropicProvider:
    NAME = "anthropic"
    DEFAULT_MODEL = "claude-3-5-haiku-20241022"

    def __init__(self):
        self.api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        self.model_name = os.environ.get("ANTHROPIC_MODEL", self.DEFAULT_MODEL)

    def available(self) -> bool:
        return bool(self.api_key) and ANTHROPIC_SDK_AVAILABLE

    def call(self, prompt: str, max_tokens: int = 256) -> str:
        client = _anthropic_mod.Anthropic(api_key=self.api_key)
        resp = client.messages.create(
            model=self.model_name,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text.strip()


class _OllamaProvider:
    NAME = "ollama"

    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model_name = settings.LLM_MODEL

    def available(self) -> bool:
        # Always mark available — HTTP call will determine actual reachability
        return True

    def call(self, prompt: str, max_tokens: int = 256) -> str:
        res = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "num_predict": max_tokens},
            },
            timeout=4,
        )
        res.raise_for_status()
        text = res.json().get("response", "").strip()
        if not text:
            raise ValueError("Empty response from Ollama")
        return text


# ---------------------------------------------------------------------------
# Main LLMClient — multi-provider fallback chain
# ---------------------------------------------------------------------------

class LLMClient:
    """Pluggable multi-provider LLM client with automatic fallback.

    Provider order (auto mode):
        Gemini → OpenAI → Anthropic → Ollama → Deterministic

    Set LLM_PROVIDER=gemini|openai|anthropic|ollama to pin a specific provider.
    """

    def __init__(self, provider: Optional[str] = None):
        self._pinned = (provider or os.getenv("LLM_PROVIDER", "auto")).lower()

        # Mock provider for tests - used only when pinned to "mock"
        class _MockProvider:
            NAME = "mock"
            def available(self) -> bool:
                return True
            def call(self, prompt: str, max_tokens: int = 256) -> str:
                return ("Feature distribution drift detected in production inference requests, "
                        "causing prediction quality degradation. "
                        "Recommended: Deploy validated model artifact and monitor accuracy recovery.")

        # Instantiate all providers once
        self._providers: Dict[str, Any] = {
            "gemini":    _GeminiProvider(),
            "openai":    _OpenAIProvider(),
            "anthropic": _AnthropicProvider(),
            "ollama":    _OllamaProvider(),
        }

        # Add mock provider only when explicitly pinned for tests
        if self._pinned == "mock":
            self._providers["mock"] = _MockProvider()

        # Build ordered chain based on pin
        if self._pinned == "auto":
            self._chain = ["gemini", "openai", "anthropic", "ollama"]
        elif self._pinned in self._providers:
            self._chain = [self._pinned]
        else:
            self._chain = ["ollama"]

    # -- Public API -----------------------------------------------------------

    def stream_explanation(self, prompt: str, chunk_size: int = 16):
        """Generator yielding token-like chunks for real-time streaming LLM UI."""
        full_response = self.call(prompt)
        text = full_response.summary
        words = text.split(" ")
        for i in range(0, len(words), 3):
            chunk = " ".join(words[i:i+3]) + (" " if i+3 < len(words) else "")
            yield chunk

    def generate_incident_explanation(
        self,
        domain: str,
        severity: str,
        metrics: Dict[str, Any],
        triggers: List[str],
        similar_incidents: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Generate a natural-language root-cause explanation.

        Tries each provider in the fallback chain; falls back to deterministic
        rules if all cloud/local providers are unavailable.
        """
        prompt = self._construct_prompt(domain, severity, metrics, triggers, similar_incidents)
        return self._call_with_fallback(prompt).to_dict()

    def call(self, prompt: str, max_tokens: int = 256) -> LLMResponse:
        """Raw prompt call — returns LLMResponse with provider metadata."""
        return self._call_with_fallback(prompt, max_tokens)

    def get_provider_status(self) -> Dict[str, Any]:
        """Returns availability status of each configured provider."""
        return {
            name: {
                "available": p.available(),
                "sdk_installed": self._sdk_installed(name),
                "api_key_set": bool(os.environ.get(f"{name.upper()}_API_KEY", "")),
            }
            for name, p in self._providers.items()
        }

    # -- Internal -------------------------------------------------------------

    def _sdk_installed(self, name: str) -> bool:
        return {
            "gemini": GEMINI_SDK_AVAILABLE,
            "openai": OPENAI_SDK_AVAILABLE,
            "anthropic": ANTHROPIC_SDK_AVAILABLE,
            "ollama": True,
        }.get(name, False)

    def _call_with_fallback(self, prompt: str, max_tokens: int = 256) -> LLMResponse:
        t0 = time.time()
        attempts: List[str] = []
        last_reason: Optional[str] = None

        for name in self._chain:
            provider = self._providers[name]
            if not provider.available():
                attempts.append(f"{name}:skipped(unavailable)")
                continue
            try:
                text = provider.call(prompt, max_tokens)
                latency_ms = (time.time() - t0) * 1000
                # Mock provider should report deterministic mode since it's a test double
                mode = "deterministic_expert_rules" if name == "mock" else (f"cloud_{name}" if name != "ollama" else f"ollama_{provider.model_name}")
                return LLMResponse(
                    summary=text,
                    mode=mode,
                    provider=name,
                    model=getattr(provider, "model_name", name),
                    latency_ms=latency_ms,
                    fallback_reason=last_reason,
                    attempts=attempts + [f"{name}:success"],
                )
            except Exception as exc:
                last_reason = f"{name}: {type(exc).__name__}: {exc}"
                attempts.append(f"{name}:failed({type(exc).__name__})")

        # All providers failed — use deterministic engine
        latency_ms = (time.time() - t0) * 1000
        det = self._deterministic_fallback(prompt)
        return LLMResponse(
            summary=det,
            mode="deterministic_expert_rules",
            provider="deterministic",
            model="rules_v1",
            latency_ms=latency_ms,
            fallback_reason=last_reason,
            attempts=attempts + ["deterministic:success"],
        )

    def _construct_prompt(
        self,
        domain: str,
        severity: str,
        metrics: Dict[str, Any],
        triggers: List[str],
        similar_incidents: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        past_context = ""
        if similar_incidents:
            lines = [
                f"- Incident {inc.get('id')}: {inc.get('root_cause')} → Fix: {inc.get('action_executed')}"
                for inc in similar_incidents[:2]
            ]
            past_context = "\nSimilar Past Incidents:\n" + "\n".join(lines)

        return (
            f"You are AegisOps AI SRE Orchestrator. Analyze this system incident:\n"
            f"Domain: {domain}\n"
            f"Severity: {severity}\n"
            f"Symptoms: {', '.join(triggers)}\n"
            f"Current Metrics: {json.dumps(metrics, default=str)}\n"
            f"{past_context}\n\n"
            f"Provide a concise 2-sentence technical root-cause explanation and recommended action:"
        )

    def _deterministic_fallback(self, prompt: str) -> str:
        """Keyword-based deterministic fallback when all LLM providers fail."""
        p = prompt.lower()
        if "ml_model" in p or "drift" in p or "accuracy" in p:
            return (
                "Feature distribution drift detected in production inference requests, "
                "causing prediction quality degradation. "
                "Recommended: Deploy validated model artifact and monitor accuracy recovery."
            )
        elif "llmops" in p or "llm" in p or "chatbot" in p or "provider" in p:
            return (
                "Upstream LLM provider failure or rate limiting detected. "
                "Recommended: Switch to designated fallback provider immediately."
            )
        elif "cpu" in p or "latency" in p or "memory" in p:
            return (
                "Service experiencing resource saturation causing latency degradation. "
                "Recommended: Restart container instance and re-verify SLO thresholds."
            )
        elif "db" in p or "database" in p or "connection" in p:
            return (
                "Database connection pool exhausted, blocking new request handling. "
                "Recommended: Recycle stale connections and scale connection pool size."
            )
        elif "network" in p or "partition" in p:
            return (
                "Network partition detected causing inter-service communication failure. "
                "Recommended: Verify network policies, DNS resolution, and retry circuit breakers."
            )
        return (
            "Anomalous system behavior detected across monitored metrics. "
            "Recommended: Run diagnostic sweep and inspect recent deployment changes."
        )
