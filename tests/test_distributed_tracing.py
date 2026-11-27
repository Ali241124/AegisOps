"""Test suite for OpenTelemetry distributed tracing and span context management."""
import pytest
from fastapi.testclient import TestClient
from aegis_core.telemetry.tracing import AegisTracer, InMemorySpanStore, global_span_store
from aegis_core.api.main import app

client = TestClient(app)

def test_aegis_tracer_manual_span_creation():
    store = InMemorySpanStore(capacity=10)
    tracer = AegisTracer(service_name="test-service")
    tracer.span_store = store

    with tracer.start_agent_span(
        name="test.agent.task",
        incident_id="inc-trace-01",
        agent_role="TestAgent",
        attributes={"key": "value"}
    ) as span:
        span.add_event("step_completed", {"items": 5})
        span.set_attribute("final_metric", 99.4)
        span.set_status("OK")

    assert len(store.spans) == 1
    recorded = store.spans[0]
    assert recorded["name"] == "test.agent.task"
    assert recorded["agent_role"] == "TestAgent"
    assert recorded["incident_id"] == "inc-trace-01"
    assert recorded["duration_ms"] >= 0.0
    assert recorded["status"] == "OK"
    assert recorded["attributes"]["final_metric"] == 99.4
    assert len(recorded["events"]) == 1

def test_child_spans_inherit_parent_trace_id():
    store = InMemorySpanStore(capacity=10)
    tracer = AegisTracer(service_name="test-service")
    tracer.span_store = store

    with tracer.start_agent_span("parent_orchestration") as parent:
        with tracer.start_agent_span("child_diagnostics", parent_trace_id=parent.trace_id) as child:
            child.set_status("OK")

    assert len(store.spans) == 2
    parent_span = next(s for s in store.spans if s["name"] == "parent_orchestration")
    child_span = next(s for s in store.spans if s["name"] == "child_diagnostics")

    assert parent_span["trace_id"] == child_span["trace_id"]
    matching = store.get_spans_by_trace_id(parent_span["trace_id"])
    assert len(matching) == 2

def test_api_tracing_endpoints_recorded_during_incident_processing():
    # 1. Trigger chaos incident (which runs orchestrator)
    res = client.post("/api/v1/chaos/inject", json={"scenario": "drift"})
    assert res.status_code == 200

    # 2. Query traces endpoint
    traces_res = client.get("/api/v1/telemetry/traces")
    assert traces_res.status_code == 200
    data = traces_res.json()
    assert "total_spans" in data
    assert data["total_spans"] > 0
    spans = data["spans"]
    assert len(spans) > 0

    # 3. Retrieve by specific trace_id
    sample_trace_id = spans[0]["trace_id"]
    single_res = client.get(f"/api/v1/telemetry/traces/{sample_trace_id}")
    assert single_res.status_code == 200
    single_data = single_res.json()
    assert single_data["trace_id"] == sample_trace_id
    assert single_data["span_count"] >= 1
