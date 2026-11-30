"""Pushes live inference traffic into target models and records pipeline/Kafka events.

Disabled automatically under pytest so unit tests stay deterministic.
"""
from __future__ import annotations

import os
import random
import threading
import time
from typing import Optional

import requests

from aegis_core.core.config import settings
from aegis_core.telemetry.live_hub import live_hub
from aegis_core.telemetry.tracing import tracer


class TargetTrafficPump:
    def __init__(self, interval_sec: float = 3.0):
        self.interval_sec = interval_sec
        self._thread: Optional[threading.Thread] = None
        self.is_running = False

    def start(self) -> None:
        if self.is_running or os.environ.get("PYTEST_CURRENT_TEST"):
            return
        if os.environ.get("AEGIS_TRAFFIC_PUMP", "1") in ("0", "false", "False"):
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self.is_running = False
        if self._thread:
            self._thread.join(timeout=2.0)

    def tick_once(self) -> None:
        """One inference + chatbot call; used by tests and the background loop."""
        t0 = time.time()
        features = [random.random() for _ in range(8)]
        model_ok = self._predict(features)
        chat_ok = self._chat()
        duration = time.time() - t0
        live_hub.record_pipeline_run("feature-engineering", model_ok, duration, 99.4 if model_ok else 72.0)
        live_hub.record_pipeline_run("model-inference-batch", model_ok, duration + 0.2, 98.8 if model_ok else 60.0)
        live_hub.record_pipeline_run("llm-chat-ingest", chat_ok, duration, 99.1 if chat_ok else 70.0)
        live_hub.publish_kafka_event({
            "topic": settings.KAFKA_TOPIC,
            "key": "inference",
            "payload": {
                "model_ok": model_ok,
                "chat_ok": chat_ok,
                "features_mean": round(sum(features) / len(features), 4),
            },
        })

    def _loop(self) -> None:
        while self.is_running:
            try:
                self.tick_once()
            except Exception:
                pass
            time.sleep(self.interval_sec)

    def _predict(self, features) -> bool:
        url = settings.TARGET_MODEL_URL.rstrip("/")
        payload = {"user_id": "telemetry-pump", "features": features}
        try:
            res = requests.post(f"{url}/predict", json=payload, timeout=1.2)
            if res.status_code == 200:
                with tracer.start_agent_span(name="target.recommendation.predict", agent_role="TrafficPump"):
                    pass
                return True
            return False
        except Exception:
            try:
                from target_services.models.recommendation_service import predict, InferenceRequest
                predict(InferenceRequest(user_id="telemetry-pump", features=features))
                with tracer.start_agent_span(name="target.recommendation.predict", agent_role="TrafficPump"):
                    pass
                return True
            except Exception:
                return False

    def _chat(self) -> bool:
        url = settings.TARGET_CHATBOT_URL.rstrip("/")
        payload = {"prompt": "health check from telemetry pump", "user_id": "telemetry-pump"}
        t0 = time.time()
        try:
            res = requests.post(f"{url}/chat", json=payload, timeout=1.2)
            lat = f"{(time.time() - t0) * 1000:.0f} ms"
            if res.status_code == 200:
                body = res.json()
                live_hub.record_llm_call({
                    "id": f"req_{int(time.time() * 1000) % 100000}",
                    "model": body.get("provider", "chatbot"),
                    "provider": body.get("provider", "primary"),
                    "prompt": payload["prompt"][:40],
                    "lat": f"{body.get('latency_ms', lat)}",
                    "tokens": str(body.get("tokens_used", 0)),
                    "status": "Success",
                })
                with tracer.start_agent_span(name="target.chatbot.chat", agent_role="TrafficPump"):
                    pass
                return True
            return False
        except Exception:
            try:
                from target_services.chatbot.chatbot_service import chat, ChatRequest
                body = chat(ChatRequest(prompt=payload["prompt"], user_id=payload["user_id"]))
                live_hub.record_llm_call({
                    "id": f"req_{int(time.time() * 1000) % 100000}",
                    "model": body.get("provider", "chatbot"),
                    "provider": body.get("provider", "in-process"),
                    "prompt": payload["prompt"][:40],
                    "lat": f"{body.get('latency_ms', 0)} ms",
                    "tokens": str(body.get("tokens_used", 0)),
                    "status": "Success",
                })
                with tracer.start_agent_span(name="target.chatbot.chat", agent_role="TrafficPump"):
                    pass
                return True
            except Exception:
                return False


traffic_pump = TargetTrafficPump()
