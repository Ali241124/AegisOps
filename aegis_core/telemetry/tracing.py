"""OpenTelemetry Distributed Tracing with Jaeger OTLP Export.

Provides:
  - AegisTracer: Creates agent-level spans with structured attributes
  - InMemorySpanStore: 500-span circular buffer for the /api/v1/telemetry/traces endpoint
  - JaegerOTLPExporter: Forwards spans to Jaeger via OTLP/gRPC when available

Environment variables:
  JAEGER_ENABLED      = true | false  (default: false)
  JAEGER_OTLP_ENDPOINT= http://jaeger:4317  (OTLP gRPC endpoint)
"""
import os
import time
import uuid
from typing import Dict, Any, List, Optional

# ── OpenTelemetry Core ────────────────────────────────────────────────────────
try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import (
        SimpleSpanProcessor,
        BatchSpanProcessor,
        SpanExporter,
        SpanExportResult,
    )
    from opentelemetry.sdk.resources import Resource
    OPENTELEMETRY_AVAILABLE = True
except ImportError:
    OPENTELEMETRY_AVAILABLE = False

# ── Jaeger OTLP Exporter (optional) ──────────────────────────────────────────
try:
    from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
    OTLP_AVAILABLE = True
except ImportError:
    try:
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        OTLP_AVAILABLE = True
    except ImportError:
        OTLP_AVAILABLE = False

JAEGER_ENABLED: bool = os.environ.get("JAEGER_ENABLED", "false").lower() == "true"
JAEGER_OTLP_ENDPOINT: str = os.environ.get("JAEGER_OTLP_ENDPOINT", "http://jaeger:4317")


# ── In-Memory Span Store ──────────────────────────────────────────────────────
class InMemorySpanStore:
    """Thread-safe circular buffer storing the most recent distributed trace spans."""

    def __init__(self, capacity: int = 500):
        self.capacity = capacity
        self.spans: List[Dict[str, Any]] = []

    def record_span(self, span_dict: Dict[str, Any]):
        self.spans.append(span_dict)
        if len(self.spans) > self.capacity:
            self.spans.pop(0)

    def get_spans_by_trace_id(self, trace_id: str) -> List[Dict[str, Any]]:
        return [s for s in self.spans if s.get("trace_id") == trace_id]

    def get_recent_spans(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.spans[-limit:][::-1]

    def clear(self):
        self.spans.clear()


global_span_store = InMemorySpanStore()


# ── AegisMemoryExporter — feeds spans into InMemorySpanStore ──────────────────
class _AegisMemoryExporter:
    """Pseudo-exporter that writes OTel ReadableSpan objects to our in-memory store."""

    def __init__(self, store: InMemorySpanStore):
        self.store = store

    def export(self, spans):
        for span in spans:
            try:
                attrs = dict(span.attributes or {})
                self.store.record_span({
                    "trace_id": format(span.context.trace_id, "032x"),
                    "span_id":  format(span.context.span_id, "016x"),
                    "name": span.name,
                    "agent_role": attrs.pop("agent.role", None),
                    "incident_id": attrs.pop("incident.id", None),
                    "start_time": span.start_time / 1e9 if span.start_time else 0,
                    "end_time":   span.end_time / 1e9 if span.end_time else 0,
                    "duration_ms": round(
                        (span.end_time - span.start_time) / 1e6
                        if span.end_time and span.start_time else 0, 2
                    ),
                    "status": span.status.status_code.name if span.status else "UNSET",
                    "attributes": attrs,
                    "events": [
                        {"name": e.name, "timestamp": e.timestamp / 1e9,
                         "attributes": dict(e.attributes or {})}
                        for e in span.events
                    ],
                })
            except Exception:
                pass
        try:
            return SpanExportResult.SUCCESS
        except Exception:
            return 0  # fallback when OTel not fully imported

    def shutdown(self):
        pass

    def force_flush(self, timeout_millis: int = 30000):
        return True


# ── AegisTracer ───────────────────────────────────────────────────────────────
class AegisTracer:
    """
    Wraps OpenTelemetry tracing with agent-level span annotations.

    When JAEGER_ENABLED=true and opentelemetry-exporter-otlp is installed,
    spans are exported to Jaeger via OTLP/gRPC in addition to the in-memory store.
    """

    def __init__(self, service_name: str = "aegisops-platform"):
        self.service_name = service_name
        self.span_store = global_span_store
        self._otel_tracer = None
        self._jaeger_active = False

        if OPENTELEMETRY_AVAILABLE:
            resource = Resource.create({"service.name": service_name, "service.version": "0.9.0"})
            provider = TracerProvider(resource=resource)

            # Always attach in-memory exporter
            memory_exporter = _AegisMemoryExporter(self.span_store)
            provider.add_span_processor(SimpleSpanProcessor(memory_exporter))

            # Optionally attach Jaeger OTLP exporter
            if JAEGER_ENABLED and OTLP_AVAILABLE:
                try:
                    otlp_exporter = OTLPSpanExporter(endpoint=JAEGER_OTLP_ENDPOINT)
                    provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
                    self._jaeger_active = True
                except Exception as exc:
                    print(f"[AegisTracer] Jaeger OTLP init failed (continuing without): {exc}")

            trace.set_tracer_provider(provider)
            self._otel_tracer = trace.get_tracer(service_name)

    @property
    def jaeger_active(self) -> bool:
        return self._jaeger_active

    def start_agent_span(
        self,
        name: str,
        incident_id: Optional[str] = None,
        agent_role: Optional[str] = None,
        parent_trace_id: Optional[str] = None,
        attributes: Optional[Dict[str, Any]] = None,
    ) -> "AgentSpanContext":
        return AgentSpanContext(
            tracer=self,
            name=name,
            incident_id=incident_id,
            agent_role=agent_role,
            parent_trace_id=parent_trace_id,
            attributes=attributes or {},
        )


# ── AgentSpanContext ──────────────────────────────────────────────────────────
class AgentSpanContext:
    """Context-manager span that records to both OTel provider and InMemorySpanStore."""

    def __init__(
        self,
        tracer: AegisTracer,
        name: str,
        incident_id: Optional[str],
        agent_role: Optional[str],
        parent_trace_id: Optional[str],
        attributes: Dict[str, Any],
    ):
        self.tracer = tracer
        self.name = name
        self.incident_id = incident_id
        self.agent_role = agent_role
        self.trace_id = parent_trace_id or str(uuid.uuid4()).replace("-", "")
        self.span_id = str(uuid.uuid4()).replace("-", "")[:16]
        self.attributes = attributes
        self.events: List[Dict[str, Any]] = []
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.status: str = "UNSET"
        self._otel_span = None

    def __enter__(self):
        self.start_time = time.time()
        # Open an OTel span if provider available
        if self.tracer._otel_tracer:
            self._otel_span = self.tracer._otel_tracer.start_span(self.name)
            if self.incident_id:
                self._otel_span.set_attribute("incident.id", self.incident_id)
            if self.agent_role:
                self._otel_span.set_attribute("agent.role", self.agent_role)
            for k, v in self.attributes.items():
                try:
                    self._otel_span.set_attribute(k, v)
                except Exception:
                    pass
        return self

    def set_attribute(self, key: str, value: Any):
        self.attributes[key] = value
        if self._otel_span:
            try:
                self._otel_span.set_attribute(key, value)
            except Exception:
                pass

    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        self.events.append({
            "name": name,
            "timestamp": time.time(),
            "attributes": attributes or {},
        })
        if self._otel_span:
            try:
                self._otel_span.add_event(name, attributes=attributes or {})
            except Exception:
                pass

    def set_status(self, status: str):
        self.status = status

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.time()
        duration_ms = (self.end_time - self.start_time) * 1000.0

        if exc_type is not None:
            self.status = "ERROR"
            self.attributes["error"] = True
            self.attributes["error.message"] = str(exc_val)
        elif self.status == "UNSET":
            self.status = "OK"

        # Record to in-memory store (direct path, independent of OTel pipeline)
        span_record = {
            "trace_id":   self.trace_id,
            "span_id":    self.span_id,
            "name":       self.name,
            "agent_role": self.agent_role,
            "incident_id": self.incident_id,
            "start_time": self.start_time,
            "end_time":   self.end_time,
            "duration_ms": round(duration_ms, 2),
            "status":     self.status,
            "attributes": self.attributes,
            "events":     self.events,
        }
        self.tracer.span_store.record_span(span_record)

        # Close OTel span (this triggers BatchSpanProcessor → Jaeger export)
        if self._otel_span:
            try:
                from opentelemetry.trace import StatusCode
                code = StatusCode.ERROR if self.status == "ERROR" else StatusCode.OK
                self._otel_span.set_status(code)
                self._otel_span.end()
            except Exception:
                pass

        return False  # Never suppress exceptions


# Global singleton
tracer = AegisTracer()
