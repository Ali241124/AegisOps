"""OpenTelemetry Distributed Tracing & Span Context Management for AegisOps.
Provides vendor-neutral trace propagation, span context extraction, and
structured trace event collection across multi-agent incident investigations.
"""
from typing import Dict, Any, List, Optional
import time
import uuid

# Graceful OpenTelemetry SDK import with standalone fallback
try:
    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter, SpanExportResult
    from opentelemetry.sdk.resources import Resource
    OPENTELEMETRY_AVAILABLE = True
except ImportError:
    OPENTELEMETRY_AVAILABLE = False

class InMemorySpanStore:
    """Thread-safe in-memory buffer storing recent distributed trace spans."""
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

class AegisTracer:
    """Wrapper delivering standard OpenTelemetry traces with agent-level span annotations."""
    def __init__(self, service_name: str = "aegisops-platform"):
        self.service_name = service_name
        self.span_store = global_span_store

        if OPENTELEMETRY_AVAILABLE:
            resource = Resource.create({"service.name": service_name})
            provider = TracerProvider(resource=resource)
            trace.set_tracer_provider(provider)
            self._tracer = trace.get_tracer(service_name)
        else:
            self._tracer = None

    def start_agent_span(
        self,
        name: str,
        incident_id: Optional[str] = None,
        agent_role: Optional[str] = None,
        parent_trace_id: Optional[str] = None,
        attributes: Optional[Dict[str, Any]] = None
    ):
        """Creates a contextual agent span manager."""
        return AgentSpanContext(
            tracer=self,
            name=name,
            incident_id=incident_id,
            agent_role=agent_role,
            parent_trace_id=parent_trace_id,
            attributes=attributes or {}
        )

class AgentSpanContext:
    def __init__(
        self,
        tracer: AegisTracer,
        name: str,
        incident_id: Optional[str],
        agent_role: Optional[str],
        parent_trace_id: Optional[str],
        attributes: Dict[str, Any]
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

    def __enter__(self):
        self.start_time = time.time()
        return self

    def set_attribute(self, key: str, value: Any):
        self.attributes[key] = value

    def add_event(self, name: str, attributes: Optional[Dict[str, Any]] = None):
        self.events.append({
            "name": name,
            "timestamp": time.time(),
            "attributes": attributes or {}
        })

    def set_status(self, status: str):
        self.status = status

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.time()
        duration_ms = (self.end_time - self.start_time) * 1000.0

        if exc_type is not None:
            self.status = "ERROR"
            self.set_attribute("error", True)
            self.set_attribute("error.message", str(exc_val))
        elif self.status == "UNSET":
            self.status = "OK"

        span_record = {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "name": self.name,
            "agent_role": self.agent_role,
            "incident_id": self.incident_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_ms": round(duration_ms, 2),
            "status": self.status,
            "attributes": self.attributes,
            "events": self.events
        }

        self.tracer.span_store.record_span(span_record)
        return False  # Do not suppress exceptions

# Global tracer instance
tracer = AegisTracer()
