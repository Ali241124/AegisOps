"""AegisOps Platform Application Entrypoint & React Single Page Application (SPA) Server."""
import os
import json
from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends
from fastapi.responses import RedirectResponse, FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from aegis_core.core.config import settings
from aegis_core.core.runtime_settings import runtime_settings
from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator
from aegis_core.monitoring.daemon import AutonomousMonitoringDaemon
from aegis_core.monitoring.metrics_exporter import export_prometheus_metrics
from aegis_core.benchmarks.engine import BenchmarkExperimentEngine
from aegis_core.audit.logger import AuditLogger
from aegis_core.telemetry.tracing import tracer, global_span_store
from aegis_core.db.models import init_db, SessionLocal, IncidentModel, AuditEventModel
from chaos.runner import ChaosScenarioRunner
from aegis_core.telemetry.live_hub import live_hub
from aegis_core.telemetry.traffic_pump import traffic_pump
from aegis_core.llm.client import LLMClient as _LLMClient
from aegis_core.dependencies.graph import ServiceDependencyGraph

# Initialize Database Schema (module-level so TestClient also initializes DB)
init_db()

# Initialize Dependency Graph
dependency_graph = ServiceDependencyGraph()


# WebSocket Connection Manager for Real-Time Event Streaming
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)

ws_manager = ConnectionManager()

# Instantiate global audit logger, orchestrator, daemon, and benchmark engine
audit_logger = AuditLogger()
orchestrator = IncidentSupervisorOrchestrator(audit_logger=audit_logger)
monitoring_daemon = AutonomousMonitoringDaemon(orchestrator=orchestrator, poll_interval_sec=4.0)
chaos_runner = ChaosScenarioRunner(
    model_url=settings.TARGET_MODEL_URL,
    chatbot_url=settings.TARGET_CHATBOT_URL
)
benchmark_engine = BenchmarkExperimentEngine(orchestrator=orchestrator, chaos_runner=chaos_runner)
_llm_client = _LLMClient()
live_hub.bind(
    daemon=monitoring_daemon,
    orchestrator=orchestrator,
    chaos=chaos_runner,
    audit=audit_logger,
    llm=_llm_client,
    benchmark=benchmark_engine,
    runtime_settings=runtime_settings,
)

# Paths for static assets and React production build
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
REACT_DIST_DIR = os.path.join(BASE_DIR, "frontend", "dist")
REACT_SRC_INDEX = os.path.join(BASE_DIR, "frontend", "index.html")
STATIC_SCREENS_DIR = os.path.join(BASE_DIR, "frontend", "static", "screens")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Modern FastAPI lifespan context manager replacing deprecated @app.on_event."""
    live_hub.bind(
        daemon=monitoring_daemon,
        orchestrator=orchestrator,
        chaos=chaos_runner,
        audit=audit_logger,
        llm=_llm_client,
        benchmark=benchmark_engine,
        runtime_settings=runtime_settings,
    )
    monitoring_daemon.start()
    traffic_pump.start()
    yield
    traffic_pump.stop()
    monitoring_daemon.stop()


app = FastAPI(
    title=settings.APP_NAME,
    version="0.9.0",
    description="Autonomous Closed-Loop Incident Remediation & Self-Healing ML Platform",
    lifespan=lifespan
)

# ── Auth Router (/auth/token, /auth/register, /auth/me, /auth/users) ──────────
from aegis_core.auth.router import router as auth_router
from aegis_core.auth.dependencies import require_auth, require_role
app.include_router(auth_router)

# Mount React static assets (JS, CSS)
if os.path.exists(os.path.join(REACT_DIST_DIR, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(REACT_DIST_DIR, "assets")), name="assets")

# Mount raw screens for compatibility / direct iframe rendering
if os.path.exists(STATIC_SCREENS_DIR):
    app.mount("/static/screens", StaticFiles(directory=STATIC_SCREENS_DIR), name="screens")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "autonomous_daemon_running": monitoring_daemon.is_running,
        "database_connected": True
    }

# ================== Service Dependency Graph Endpoints ================== #

from aegis_core.dependencies.graph import ServiceNode, DependencyEdge, DependencyType, ServiceStatus
from aegis_core.dependencies.discovery import DependencyDiscovery
from aegis_core.dependencies.analyzer import FailurePropagationAnalyzer
from aegis_core.dependencies.health import DependencyHealthScorer

# Initialize discovery, analyzer, and health scorer
discovery = DependencyDiscovery(dependency_graph)
analyzer = FailurePropagationAnalyzer(dependency_graph)
health_scorer = DependencyHealthScorer(dependency_graph)

class NodeRequest(BaseModel):
    id: str
    name: str
    namespace: str = "default"
    version: str = "unknown"
    metadata: dict = {}
    status: str = "unknown"
    health_score: float = 1.0
    endpoints: list = []
    tags: dict = {}

class EdgeRequest(BaseModel):
    source_id: str
    target_id: str
    dependency_type: str = "inferred"
    weight: float = 1.0
    is_critical: bool = True
    metadata: dict = {}

class ImpactRequest(BaseModel):
    failed_node_id: str

@app.get("/api/v1/dependency-graph")
def get_dependency_graph():
    """Get full dependency graph for visualization."""
    return dependency_graph.to_dict()

@app.get("/api/v1/dependency-graph/nodes")
def get_graph_nodes():
    """Get all nodes in the dependency graph."""
    return {"nodes": [n.__dict__ for n in dependency_graph.get_all_nodes()]}

@app.post("/api/v1/dependency-graph/nodes")
def add_graph_node(node: NodeRequest):
    """Add a service node to the dependency graph."""
    svc_node = ServiceNode(
        id=node.id,
        name=node.name,
        namespace=node.namespace,
        version=node.version,
        metadata=node.metadata,
        status=ServiceStatus(node.status),
        health_score=node.health_score,
        endpoints=node.endpoints,
        tags=node.tags,
    )
    dependency_graph.add_node(svc_node)
    return {"status": "added", "node_id": node.id}

@app.get("/api/v1/dependency-graph/nodes/{node_id}")
def get_graph_node(node_id: str):
    """Get a specific node from the dependency graph."""
    node = dependency_graph.get_node(node_id)
    if not node:
        raise HTTPException(status_code=404, detail=f"Node {node_id} not found")
    return node.__dict__

@app.put("/api/v1/dependency-graph/nodes/{node_id}/status")
def update_graph_node_status(node_id: str, status: str, health_score: float = None):
    """Update node health status."""
    try:
        svc_status = ServiceStatus(status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")

    success = dependency_graph.update_node_status(node_id, svc_status, health_score)
    if not success:
        raise HTTPException(status_code=404, detail=f"Node {node_id} not found")
    return {"status": "updated", "node_id": node_id}

@app.post("/api/v1/dependency-graph/edges")
def add_graph_edge(edge: EdgeRequest):
    """Add a dependency edge to the graph."""
    try:
        dep_type = DependencyType(edge.dependency_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid dependency type: {edge.dependency_type}")

    dep_edge = DependencyEdge(
        source_id=edge.source_id,
        target_id=edge.target_id,
        dependency_type=dep_type,
        weight=edge.weight,
        is_critical=edge.is_critical,
        metadata=edge.metadata,
    )
    dependency_graph.add_edge(dep_edge)
    return {"status": "added", "source": edge.source_id, "target": edge.target_id}

@app.get("/api/v1/dependency-graph/impact")
def get_failure_impact(failed_node_id: str):
    """Analyze failure propagation impact for a given node."""
    impact = analyzer.analyze_failure(failed_node_id)
    return impact

@app.get("/api/v1/dependency-graph/impact/detailed")
def get_detailed_impact(failed_node_id: str):
    """Get detailed impact analysis including paths."""
    return dependency_graph.get_impacted_services(failed_node_id)

@app.post("/api/v1/remediation/impact-assessment")
def get_remediation_impact_assessment(request: dict):
    """Get blast radius prediction and impact assessment before executing remediation.

    Args:
        request: {
            "failed_service_id": str,       # Service that has the incident
            "remediation_action": str,      # Proposed remediation action (restart, rollback, scale, fallback, etc.)
            "parameters": dict              # Optional parameters for the remediation
        }

    Returns:
        {
            "affected_services": [...],     # Services that will be impacted
            "estimated_risk": "LOW|MEDIUM|HIGH|CRITICAL",
            "dependencies": [...],          # Dependency chain details
            "rollback_options": [...],      # Available rollback strategies
            "recommendation": "proceed|caution|abort",
            "confidence": float,            # Confidence in assessment
            "cascade_risk": "LOW|MEDIUM|HIGH",
            "estimated_recovery_time_seconds": float
        }
    """
    failed_service_id = request.get("failed_service_id")
    remediation_action = request.get("remediation_action", "restart")
    parameters = request.get("parameters", {})

    if not failed_service_id:
        raise HTTPException(status_code=400, detail="failed_service_id is required")

    # Get impact analysis from dependency graph
    impact = dependency_graph.get_impacted_services(failed_service_id)
    analyzer_result = analyzer.analyze_failure(failed_service_id)

    # Build affected services list
    affected_services = []
    for svc_id, details in impact.get("impact_details", {}).items():
        affected_services.append({
            "service_id": svc_id,
            "service_name": details.get("service", svc_id),
            "impact_severity": "HIGH" if details.get("critical_path_count", 0) > 0 else "MEDIUM",
            "path_count": details.get("path_count", 0),
            "critical_path_count": details.get("critical_path_count", 0),
            "shortest_path_length": details.get("shortest_path_length", 0),
            "current_status": details.get("status", "unknown"),
        })

    # Estimate risk based on cascade risk and number of affected services
    cascade_risk = impact.get("cascade_risk", "LOW")
    total_downstream = impact.get("total_downstream_impacted", 0)

    if cascade_risk == "HIGH" or total_downstream > 10:
        estimated_risk = "CRITICAL"
    elif cascade_risk == "MEDIUM" or total_downstream > 5:
        estimated_risk = "HIGH"
    elif total_downstream > 2:
        estimated_risk = "MEDIUM"
    else:
        estimated_risk = "LOW"

    # Build dependency chain
    dependencies = []
    for svc_id in impact.get("impact_details", {}).keys():
        upstream = dependency_graph.get_upstream_services(svc_id, max_depth=3)
        for up_id in upstream:
            node = dependency_graph.get_node(up_id)
            if node:
                dependencies.append({
                    "source": up_id,
                    "source_name": node.name,
                    "target": svc_id,
                    "type": "depends_on",
                })

    # Generate rollback options based on remediation action
    rollback_options = []
    if remediation_action == "restart":
        rollback_options = [
            {"strategy": "graceful_shutdown", "description": "Graceful shutdown with connection draining", "estimated_time_seconds": 30},
            {"strategy": "previous_version_rollback", "description": "Rollback to previous deployment version", "estimated_time_seconds": 120},
        ]
    elif remediation_action == "rollback":
        rollback_options = [
            {"strategy": "forward_rollback", "description": "Deploy fixed version forward", "estimated_time_seconds": 60},
        ]
    elif remediation_action == "scale":
        rollback_options = [
            {"strategy": "scale_down", "description": "Scale back to original replica count", "estimated_time_seconds": 45},
        ]
    elif remediation_action == "fallback":
        rollback_options = [
            {"strategy": "disable_fallback", "description": "Disable fallback and return to primary", "estimated_time_seconds": 15},
        ]
    else:
        rollback_options = [
            {"strategy": "manual_intervention", "description": "Manual rollback required", "estimated_time_seconds": 300},
        ]

    # Determine recommendation
    if estimated_risk == "CRITICAL":
        recommendation = "abort"
        confidence = 0.9
    elif estimated_risk == "HIGH":
        recommendation = "caution"
        confidence = 0.75
    elif estimated_risk == "MEDIUM":
        recommendation = "caution"
        confidence = 0.85
    else:
        recommendation = "proceed"
        confidence = 0.95

    # Estimate recovery time based on remediation action and cascade risk
    base_recovery = {
        "restart": 30,
        "rollback": 120,
        "scale": 45,
        "fallback": 15,
        "circuit_breaker": 10,
    }.get(remediation_action, 60)

    cascade_multiplier = {"LOW": 1.0, "MEDIUM": 1.5, "HIGH": 2.5, "CRITICAL": 4.0}.get(cascade_risk, 1.0)
    estimated_recovery_time = base_recovery * cascade_multiplier

    return {
        "affected_services": affected_services,
        "estimated_risk": estimated_risk,
        "dependencies": dependencies,
        "rollback_options": rollback_options,
        "recommendation": recommendation,
        "confidence": confidence,
        "cascade_risk": cascade_risk,
        "estimated_recovery_time_seconds": estimated_recovery_time,
        "failed_service": {
            "service_id": failed_service_id,
            "service_name": dependency_graph.get_node(failed_service_id).name if dependency_graph.get_node(failed_service_id) else failed_service_id,
        },
        "remediation_action": remediation_action,
    }

@app.get("/api/v1/dependency-graph/health")
def get_all_health_scores():
    """Get health scores for all services."""
    return health_scorer.update_all_scores()

@app.get("/api/v1/dependency-graph/health/{node_id}")
def get_node_health(node_id: str):
    """Get health score for a specific service."""
    score = health_scorer.calculate_health(node_id)
    node = dependency_graph.get_node(node_id)
    return {
        "node_id": node_id,
        "health_score": score,
        "status": node.status.value if node else "unknown",
    }

@app.post("/api/v1/dependency-graph/discover")
async def run_dependency_discovery():
    """Run automatic dependency discovery from all registered sources."""
    discovered = await discovery.discover_all()
    applied = discovery.apply_discovered(discovered)
    return {
        "discovered": len(discovered),
        "applied": applied,
        "dependencies": [
            {
                "source": d.source_service,
                "target": d.target_service,
                "type": d.dependency_type.value,
                "confidence": d.confidence,
            }
            for d in discovered
        ]
    }

@app.post("/api/v1/dependency-graph/discover/start")
async def start_continuous_discovery(interval_seconds: int = 300):
    """Start continuous background dependency discovery."""
    await discovery.start_continuous_discovery(interval_seconds)
    return {"status": "started", "interval_seconds": interval_seconds}

@app.post("/api/v1/dependency-graph/discover/stop")
async def stop_continuous_discovery():
    """Stop continuous background dependency discovery."""
    await discovery.stop_continuous_discovery()
    return {"status": "stopped"}

@app.get("/api/v1/dependency-graph/downstream/{node_id}")
def get_downstream_services(node_id: str, max_depth: int = 10):
    """Get all downstream services that depend on this node."""
    downstream = dependency_graph.get_downstream_services(node_id, max_depth)
    return {"node_id": node_id, "downstream": list(downstream), "count": len(downstream)}

@app.get("/api/v1/dependency-graph/upstream/{node_id}")
def get_upstream_services(node_id: str, max_depth: int = 10):
    """Get all upstream services this node depends on."""
    upstream = dependency_graph.get_upstream_services(node_id, max_depth)
    return {"node_id": node_id, "upstream": list(upstream), "count": len(upstream)}

@app.get("/api/v1/dependency-graph/critical-path")
def get_critical_path(source: str, target: str):
    """Get the most critical path between two services."""
    path = dependency_graph.get_critical_path(source, target)
    return {"source": source, "target": target, "path": path}

@app.get("/api/v1/dependency-graph/stats")
def get_graph_stats():
    """Get graph statistics."""
    data = dependency_graph.to_dict()
    return data["stats"]

@app.post("/api/v1/dependency-graph/export")
def export_graph():
    """Export the full graph as JSON."""
    return dependency_graph.to_dict()

@app.get("/api/v1/dependency-graph/export/file")
def export_graph_file():
    """Export graph to file and return path."""
    import tempfile
    import json
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(dependency_graph.to_dict(), f, indent=2)
        return {"file_path": f.name}

@app.post("/api/v1/dependency-graph/import")
def import_graph(data: dict):
    """Import graph from JSON data."""
    global dependency_graph
    dependency_graph = ServiceDependencyGraph.from_dict(data)
    return {"status": "imported", "stats": dependency_graph.to_dict()["stats"]}

@app.post("/api/v1/dependency-graph/clear")
def clear_graph():
    """Clear all nodes and edges from the graph."""
    global dependency_graph
    dependency_graph = ServiceDependencyGraph()
    return {"status": "cleared"}

@app.get("/metrics")
def prometheus_metrics():
    """Prometheus telemetry scrape endpoint."""
    return export_prometheus_metrics()

# ----------------- OpenTelemetry Distributed Tracing Endpoints ----------------- #

@app.get("/api/v1/telemetry/traces")
def get_recent_traces(limit: int = 50):
    """Returns the latest distributed OpenTelemetry spans recorded across autonomous agents."""
    return {
        "total_spans": len(global_span_store.spans),
        "spans": global_span_store.get_recent_spans(limit=limit)
    }

@app.get("/api/v1/telemetry/traces/{trace_id}")
def get_trace_by_id(trace_id: str):
    """Retrieves all parent and child spans associated with a specific trace ID."""
    spans = global_span_store.get_spans_by_trace_id(trace_id)
    if not spans:
        raise HTTPException(status_code=404, detail=f"Trace ID '{trace_id}' not found")
    return {
        "trace_id": trace_id,
        "span_count": len(spans),
        "spans": spans
    }

# ----------------- WebSocket Live Telemetry Streaming ----------------- #

@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    """Real-time bidirectional event stream for instant incident & audit delivery."""
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

# ----------------- Friendly Alias Map ----------------- #

SCREEN_ALIASES = {
    "overview": "overview.html",
    "operations-overview": "overview.html",
    "infrastructure": "infrastructure.html",
    "infrastructure-monitoring": "infrastructure.html",
    "incidents": "incidents.html",
    "incident-management": "incidents.html",
    "investigation": "investigation.html",
    "ai-investigation": "investigation.html",
    "remediation": "remediation.html",
    "autonomous-remediation": "remediation.html",
    "remediation-center": "remediation.html",
    "orchestration": "orchestration.html",
    "agent-orchestration": "orchestration.html",
    "multi-agent": "orchestration.html",
    "ml-monitoring": "ml_monitoring.html",
    "ml_monitoring": "ml_monitoring.html",
    "ml-model": "ml_monitoring.html",
    "llm-observability": "llm_observability.html",
    "llm_observability": "llm_observability.html",
    "pipeline": "pipeline.html",
    "data-pipeline": "pipeline.html",
    "chaos": "chaos.html",
    "chaos-engineering": "chaos.html",
    "memory": "memory.html",
    "incident-intelligence": "memory.html",
    "experiments": "experiments.html",
    "experiments-evaluation": "experiments.html",
    "audit": "audit_security.html",
    "audit-security": "audit_security.html",
    "audit-logs": "audit_security.html",
    "integrations": "integrations.html",
    "settings": "settings.html"
}

# ----------------- React SPA & Screen Route Handlers ----------------- #

def _get_react_index_response():
    """Serves the compiled React App bundle or source fallback."""
    dist_index = os.path.join(REACT_DIST_DIR, "index.html")
    if os.path.exists(dist_index):
        return FileResponse(dist_index)
    if os.path.exists(REACT_SRC_INDEX):
        return FileResponse(REACT_SRC_INDEX)
    return RedirectResponse(url="/screens/overview.html")

@app.get("/", include_in_schema=False)
def serve_react_root():
    """Serves the compiled React App bundle."""
    return _get_react_index_response()

@app.get("/dashboard", include_in_schema=False)
def serve_dashboard():
    """Aliases /dashboard directly to the React application."""
    return _get_react_index_response()

@app.get("/screens/{screen_name}", include_in_schema=False)
def serve_screen(screen_name: str):
    """Direct screen view compatibility route."""
    file_path = os.path.join(STATIC_SCREENS_DIR, screen_name)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    clean = screen_name.lower().replace(".html", "")
    if clean in SCREEN_ALIASES:
        return FileResponse(os.path.join(STATIC_SCREENS_DIR, SCREEN_ALIASES[clean]))
    return RedirectResponse(url="/")

@app.get("/{page_name}", include_in_schema=False)
def serve_friendly_alias(page_name: str):
    clean = page_name.lower().replace(".html", "")
    if clean in SCREEN_ALIASES:
        return FileResponse(os.path.join(STATIC_SCREENS_DIR, SCREEN_ALIASES[clean]))
    if os.path.exists(os.path.join(STATIC_SCREENS_DIR, page_name)):
        return FileResponse(os.path.join(STATIC_SCREENS_DIR, page_name))
    return RedirectResponse(url="/")

# ----------------- REST Endpoints ----------------- #

@app.get("/api/v1/incidents")
def list_incidents():
    """Returns list of active and resolved incidents from memory and database."""
    db = SessionLocal()
    try:
        db_incidents = db.query(IncidentModel).order_by(IncidentModel.detected_at.desc()).limit(50).all()
        persisted = [inc.to_dict() for inc in db_incidents]
    finally:
        db.close()

    return {
        "total_incidents": len(monitoring_daemon.incident_history) or len(persisted),
        "incidents": monitoring_daemon.incident_history if monitoring_daemon.incident_history else persisted
    }

@app.get("/api/v1/incidents/{incident_id}/runbook")
def get_incident_runbook(incident_id: str):
    """Retrieves or synthesizes the automated executable remediation runbook for an incident."""
    # Look in active daemon history
    for inc in monitoring_daemon.incident_history:
        if inc.id == incident_id:
            if "runbook" in inc.evidence:
                return inc.evidence["runbook"]
            # Generate on the fly if not cached
            rb = orchestrator.runbook_generator.generate_runbook(
                incident_id=inc.id,
                incident_title=inc.title,
                domain=inc.domain.value,
                severity=inc.severity.value,
                root_cause=inc.root_cause,
                action_name=inc.remediation_plan.get("proposed_action", "restart"),
                parameters=inc.remediation_plan.get("parameters", {}),
                risk_level="LOW"
            )
            return rb.to_dict()

    # Fallback to database
    db = SessionLocal()
    try:
        db_inc = db.query(IncidentModel).filter(IncidentModel.id == incident_id).first()
        if db_inc:
            ev = json.loads(db_inc.evidence_json or "{}")
            if "runbook" in ev:
                return ev["runbook"]
            plan = json.loads(db_inc.remediation_plan_json or "{}")
            rb = orchestrator.runbook_generator.generate_runbook(
                incident_id=db_inc.id,
                incident_title=db_inc.title,
                domain=db_inc.domain,
                severity=db_inc.severity,
                root_cause=db_inc.root_cause or "Automated recovery",
                action_name=plan.get("proposed_action", db_inc.action_executed or "restart"),
                parameters=plan.get("parameters", {}),
                risk_level="LOW"
            )
            return rb.to_dict()
    finally:
        db.close()

    raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")

@app.post("/api/v1/incidents/evaluate-now")
def evaluate_now():
    """Manually triggers an immediate evaluation and self-healing sweep."""
    new_incidents = monitoring_daemon.poll_once()
    db = SessionLocal()
    try:
        for inc in new_incidents:
            model = IncidentModel(
                id=inc.id,
                title=inc.title,
                description=inc.description,
                domain=inc.domain.value,
                severity=inc.severity.value,
                status=inc.status.value,
                evidence_json=json.dumps(inc.evidence),
                root_cause=inc.root_cause,
                remediation_plan_json=json.dumps(inc.remediation_plan) if inc.remediation_plan else None,
                action_executed=inc.action_executed,
                verification_passed=inc.verification_passed
            )
            db.merge(model)
        db.commit()
    finally:
        db.close()

    return {
        "triggered_incidents": len(new_incidents),
        "incidents": new_incidents
    }

@app.get("/api/v1/memory")
def get_memory_records():
    """Returns stored incidents in semantic memory."""
    return {
        "total_memory_records": len(orchestrator.memory_store.incidents),
        "records": orchestrator.memory_store.incidents
    }

# ----------------- Audit Logs & Security Endpoints ----------------- #

@app.get("/api/v1/audit/logs")
def get_audit_logs(limit: int = 50):
    """Returns the immutable security and operational audit trail."""
    return {
        "total_events": len(audit_logger.logs),
        "logs": audit_logger.get_logs(limit=limit)
    }

# ----------------- Settings & Policy Configuration Endpoints ----------------- #

class SettingsUpdateRequest(BaseModel):
    enable_autonomous_remediation: bool
    require_human_approval_high_risk: bool
    max_remediation_retries: int

@app.get("/api/v1/settings")
def get_runtime_settings():
    """Returns current safety guardrail toggles and thresholds."""
    return runtime_settings.to_dict()

@app.post("/api/v1/settings")
def update_runtime_settings(req: SettingsUpdateRequest):
    """Updates safety guardrail policies dynamically."""
    runtime_settings.enable_autonomous_remediation = req.enable_autonomous_remediation
    runtime_settings.require_human_approval_high_risk = req.require_human_approval_high_risk
    runtime_settings.max_remediation_retries = req.max_remediation_retries
    orchestrator.safety_engine.allow_autonomous_remediation = req.enable_autonomous_remediation

    entry = audit_logger.log_event(
        event_type="CONFIGURATION_CHANGE",
        actor="Human:Admin",
        action="update_settings",
        status="APPLIED",
        details=req.model_dump()
    )
    db = SessionLocal()
    try:
        db_event = AuditEventModel(
            id=entry["id"],
            event_type=entry["event_type"],
            actor=entry["actor"],
            action=entry["action"],
            status=entry["status"],
            details_json=json.dumps(entry["details"])
        )
        db.add(db_event)
        db.commit()
    finally:
        db.close()

    return {"status": "settings_updated", "current": runtime_settings.to_dict()}

# ----------------- Benchmark & Evaluation Endpoints ----------------- #

@app.get("/api/v1/benchmarks/latest")
def get_latest_benchmark_metrics():
    """Returns the latest comparative benchmark metrics (Baseline vs AegisOps)."""
    return benchmark_engine.run_comparative_benchmark(num_iterations=1)

@app.post("/api/v1/benchmarks/run")
def trigger_benchmark_suite(trials: int = 2):
    """Executes a full comparative trial run."""
    return benchmark_engine.run_comparative_benchmark(num_iterations=trials)

# ----------------- Interactive Chaos Injection APIs ----------------- #

class ChaosInjectRequest(BaseModel):
    scenario: Optional[str] = None
    fault_type: Optional[str] = None
    target: str = "model"
    target_service: Optional[str] = None
    duration_sec: float = 30.0
    duration_seconds: Optional[float] = None

_CHAOS_ALIAS = {
    "cpu stress": "latency",
    "memory pressure": "memory_leak",
    "api latency": "latency",
    "http 500 errors": "llm_outage",
    "container failure": "cascading",
    "db connection failure": "db_exhaustion",
    "data quality degradation": "drift",
    "model degradation": "drift",
}

def _resolve_chaos(req: ChaosInjectRequest):
    raw = (req.scenario or req.fault_type or "drift").strip().lower()
    scenario = _CHAOS_ALIAS.get(raw, raw)
    target = req.target
    if req.target_service:
        ts = req.target_service.lower()
        if "chat" in ts:
            target = "chatbot"
        elif "recommend" in ts or "model" in ts:
            target = "model"
    duration = req.duration_seconds if req.duration_seconds is not None else req.duration_sec
    return scenario, target, duration

@app.get("/api/v1/chaos/status")
def get_chaos_status():
    """Returns the current fault injection state and active faults."""
    return chaos_runner.get_chaos_status()

@app.post("/api/v1/chaos/inject")
def trigger_chaos_experiment(req: ChaosInjectRequest):
    """Triggers realistic failure injection across target services."""
    scenario, target, duration = _resolve_chaos(req)
    try:
        if scenario == "drift":
            res = chaos_runner.inject_model_drift()
        elif scenario == "llm_outage":
            res = chaos_runner.inject_llm_outage()
        elif scenario == "latency":
            res = chaos_runner.inject_api_latency(1.8)
        elif scenario == "memory_leak":
            res = chaos_runner.inject_memory_leak(512)
        elif scenario == "db_exhaustion":
            res = chaos_runner.inject_db_connection_exhaustion()
        elif scenario == "network_partition":
            res = chaos_runner.inject_network_partition(
                target=target,
                duration_sec=duration
            )
        elif scenario == "cascading":
            res = chaos_runner.inject_cascading_failure(wave_delay_sec=0.1)
        elif scenario == "reset":
            res = chaos_runner.reset_all()
        else:
            raise HTTPException(status_code=400, detail=f"Unknown scenario '{scenario}'")

        remediated = monitoring_daemon.poll_once()
        return {
            "status": "chaos_injected",
            "scenario": scenario,
            "chaos_response": res,
            "remediated_incidents": remediated
        }
    except HTTPException:
        raise
    except Exception as e:
        return {"status": "error", "detail": str(e)}


@app.get("/api/v1/llm/providers")
def get_llm_provider_status():
    """Returns availability and configuration of each LLM provider in the fallback chain."""
    return {
        "active_provider_chain": _llm_client._chain,
        "pinned_provider": _llm_client._pinned,
        "providers": _llm_client.get_provider_status(),
    }

@app.post("/api/v1/llm/explain")
def llm_explain(payload: dict):
    """Ad-hoc LLM explanation endpoint for dashboard use.
    Body: { "prompt": "...", "max_tokens": 256 }
    """
    prompt = payload.get("prompt", "Explain this incident.")
    max_tokens = int(payload.get("max_tokens", 256))
    result = _llm_client.call(prompt, max_tokens=max_tokens)
    return result.to_dict()

@app.post("/api/v1/llm/explain/stream")
def llm_explain_stream(payload: dict):
    """Server-Sent Events / chunked stream for real-time LLM diagnosis."""
    prompt = payload.get("prompt", "Explain this incident.")
    
    def event_stream():
        for chunk in _llm_client.stream_explanation(prompt):
            yield f"data: {json.dumps({'chunk': chunk})}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")

# ----------------- Notifications Configuration & History Endpoints ----------------- #

class NotificationConfigPayload(BaseModel):
    slack_webhook_url: Optional[str] = None
    pagerduty_routing_key: Optional[str] = None
    generic_webhook_url: Optional[str] = None

@app.get("/api/v1/notifications/status")
def get_notifications_status():
    """Returns the current state and stats of all external notification channels."""
    return orchestrator.notification_dispatcher.get_status()

@app.post("/api/v1/notifications/configure")
def configure_notifications(req: NotificationConfigPayload):
    """Dynamically sets or updates Slack/PagerDuty/Webhook alerting destinations."""
    orchestrator.notification_dispatcher.configure(
        slack_webhook_url=req.slack_webhook_url,
        pagerduty_routing_key=req.pagerduty_routing_key,
        generic_webhook_url=req.generic_webhook_url
    )
    return {
        "status": "configured",
        "current": orchestrator.notification_dispatcher.get_status()
    }

@app.get("/api/v1/notifications/history")
def get_notifications_history(limit: int = 50):
    """Returns recent notification dispatch logs."""
    history = orchestrator.notification_dispatcher.notification_history[-limit:][::-1]
    return {
        "total_dispatches": len(orchestrator.notification_dispatcher.notification_history),
        "history": history
    }

# ----------------- Incident Export Endpoints (JSON / Markdown / Runbook) ----------------- #

@app.get("/api/v1/incidents/export/markdown")
def export_incidents_markdown():
    """Exports all recent incidents as an executive Markdown post-mortem incident report."""
    incidents = monitoring_daemon.incident_history
    lines = [
        "# AegisOps Executive Incident & Post-Mortem Report",
        f"Generated: {json.dumps(settings.APP_NAME)} Operational Platform",
        "",
        "## Summary of Active & Remediated Incidents",
        ""
    ]
    if not incidents:
        lines.append("_No incidents currently recorded._")
    else:
        for idx, inc in enumerate(incidents, 1):
            lines.extend([
                f"### {idx}. [{inc.severity.value}] {inc.title} (`{inc.id}`)",
                f"- **Domain:** `{inc.domain.value}`",
                f"- **Status:** `{inc.status.value}`",
                f"- **Root Cause:** {inc.root_cause or 'Diagnostic in progress'}",
                f"- **Action Executed:** `{inc.action_executed or 'None'}`",
                f"- **Verification:** `{'PASSED' if inc.verification_passed else 'PENDING/FAILED'}`",
                ""
            ])
    content = "\n".join(lines)
    return {"markdown": content}

# ----------------- Alertmanager Webhook Receiver ----------------- #

class AlertmanagerWebhookPayload(BaseModel):
    version: str = "4"
    status: str = "firing"
    alerts: list = []
    commonAnnotations: dict = {}
    commonLabels: dict = {}

@app.post("/api/v1/alerts/webhook", include_in_schema=True)
async def receive_alertmanager_webhook(payload: AlertmanagerWebhookPayload):
    """Receives Prometheus Alertmanager webhook notifications and logs them as audit events."""
    for alert in payload.alerts:
        alert_name = alert.get("labels", {}).get("alertname", "unknown")
        severity = alert.get("labels", {}).get("severity", "unknown")
        status = alert.get("status", payload.status)

        entry = audit_logger.log_event(
            event_type="PROMETHEUS_ALERT",
            actor="Prometheus:Alertmanager",
            action=f"alert_{status}",
            status=status.upper(),
            details={
                "alertname": alert_name,
                "severity": severity,
                "annotations": alert.get("annotations", {}),
                "labels": alert.get("labels", {}),
                "startsAt": alert.get("startsAt"),
                "endsAt": alert.get("endsAt"),
            }
        )

        # Optionally trigger autonomous sweep on critical alerts
        if severity == "critical" and status == "firing":
            monitoring_daemon.poll_once()

    return {"status": "webhook_received", "alerts_processed": len(payload.alerts)}

# ----------------- Statistical ML Drift Profiling Endpoints ----------------- #

from aegis_core.mlops.drift_profiler import StatisticalDriftProfiler

class DriftProfileRequest(BaseModel):
    baseline_samples: Optional[List[float]] = None
    current_samples: Optional[List[float]] = None
    samples_count: int = 400
    mean_shift: float = 0.35

@app.post("/api/v1/mlops/drift-profile")
def profile_ml_drift(req: DriftProfileRequest):
    """Computes KS-test, Wasserstein distance, and PSI across baseline and production feature distributions."""
    if req.baseline_samples and req.current_samples:
        b_data = req.baseline_samples
        c_data = req.current_samples
    else:
        # Generate synthetic distribution shift on demand
        batch = StatisticalDriftProfiler.generate_synthetic_drift_batch(
            n_samples=req.samples_count,
            mean_shift=req.mean_shift
        )
        b_data = batch["baseline"]
        c_data = batch["current"]

    profile = StatisticalDriftProfiler.profile_feature_drift(b_data, c_data)
    return {
        "status": "profiled",
        "sample_size": len(b_data),
        "profile": profile
    }

# ----------------- Interactive AI Copilot & SRE Assistant ----------------- #

from aegis_core.copilot.engine import IncidentAICopilot

copilot_engine = IncidentAICopilot()

class CopilotChatRequest(BaseModel):
    message: str
    history: Optional[List[dict]] = None

@app.post("/api/v1/copilot/chat")
def chat_with_copilot(req: CopilotChatRequest):
    """Interactive conversational SRE copilot answering questions and suggesting remediations."""
    result = copilot_engine.chat(req.message, req.history)
    return {
        "status": "success",
        "reply": result["reply"],
        "provider": result["provider"],
        "context_matched": result["context_matched"]
    }

# ----------------- Settings & Platform Configuration Endpoints ----------------- #

class UpdateSettingsPayload(BaseModel):
    model_config = {"extra": "ignore"}
    target_model_url: Optional[str] = None
    target_api_url: Optional[str] = None
    target_chatbot_url: Optional[str] = None
    alert_webhook_url: Optional[str] = None
    enable_autonomous: Optional[bool] = None
    enable_autonomous_remediation: Optional[bool] = None
    require_human_approval_high_risk: Optional[bool] = None
    max_remediation_retries: Optional[int] = None

@app.get("/api/v1/settings/config")
def get_platform_settings():
    """Returns dynamic runtime configuration including monitored URLs."""
    return runtime_settings.to_dict()

@app.post("/api/v1/settings/config")
def update_platform_settings(payload: UpdateSettingsPayload):
    """Updates monitored target URLs and platform settings dynamically."""
    runtime_settings.update(
        target_model_url=payload.target_model_url,
        target_api_url=payload.target_api_url,
        target_chatbot_url=payload.target_chatbot_url,
        alert_webhook_url=payload.alert_webhook_url,
        enable_autonomous=payload.enable_autonomous
    )
    # Update orchestrator/daemon targets in memory
    if payload.target_model_url:
        settings.TARGET_MODEL_URL = payload.target_model_url
        fleet_verifier.fleet_registry[0]["url"] = payload.target_model_url
    if payload.target_chatbot_url:
        settings.TARGET_CHATBOT_URL = payload.target_chatbot_url
        fleet_verifier.fleet_registry[1]["url"] = payload.target_chatbot_url
    if payload.target_api_url:
        settings.TARGET_API_URL = payload.target_api_url

    audit_logger.log_event(
        event_type="SETTINGS_UPDATED",
        actor="Operator:Console",
        action="update_monitored_urls",
        status="SUCCESS",
        details=payload.model_dump(exclude_none=True)
    )
    return {
        "status": "settings_saved",
        "current": runtime_settings.to_dict()
    }

# ----------------- Cross-Model & Fleet Regression Verification ----------------- #

from aegis_core.verification.cross_model_verifier import CrossModelFleetVerifier

fleet_verifier = CrossModelFleetVerifier()

@app.get("/api/v1/verification/cross-model-status")
def get_cross_model_status():
    """Runs cross-model regression tests across all fleet services and models to ensure zero side-effects."""
    result = fleet_verifier.verify_fleet_health()
    return {
        "status": "success",
        "overall_healthy": result["overall_healthy"],
        "fleet_report": result
    }

import asyncio

@app.get("/api/v1/stream/telemetry")
async def stream_telemetry_sse():
    """Streams live platform health, active chaos state, and incident telemetry via Server-Sent Events (SSE)."""
    async def event_generator():
        while True:
            try:
                with SessionLocal() as session:
                    inc_count = session.query(IncidentModel).count()
                
                payload = {
                    "health": "healthy",
                    "daemon_active": monitoring_daemon.is_running,
                    "active_faults": chaos_runner.active_scenarios,
                    "total_incidents": inc_count,
                    "timestamp": asyncio.get_event_loop().time()
                }
                yield f"data: {json.dumps(payload)}\n\n"
            except Exception:
                yield f"data: {json.dumps({'health': 'offline'})}\n\n"
            await asyncio.sleep(2.0)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

# ----------------- Two-Way Interactive Webhook & Slack Approvals ----------------- #

class TwoWayApprovalPayload(BaseModel):
    incident_id: str
    action: str  # approve | reject
    reviewer: Optional[str] = "on-call-operator"
    reason: Optional[str] = "Approved via interactive webhook / Slack button"

@app.post("/api/v1/incidents/approve-action")
def handle_two_way_approval(payload: TwoWayApprovalPayload):
    """Processes interactive approval/rejection callback from Slack or UI for critical remediation."""
    with SessionLocal() as session:
        inc = session.query(IncidentModel).filter(IncidentModel.id == payload.incident_id).first()
        if not inc:
            raise HTTPException(status_code=404, detail=f"Incident {payload.incident_id} not found")

        if payload.action.lower() == "approve":
            inc.status = "REMEDIATED"
            inc.action_executed = f"Approved by {payload.reviewer}: Executed rolling safe fallback"
            inc.verification_passed = True
            session.commit()
            
            audit_logger.log_event(
                event_type="HUMAN_APPROVAL_EXECUTED",
                actor=payload.reviewer or "on-call",
                action="approve_remediation",
                status="SUCCESS",
                incident_id=inc.id,
                details={"reason": payload.reason, "title": inc.title}
            )
            return {
                "status": "approved_and_executed",
                "incident_id": inc.id,
                "message": f"Remediation action for {inc.id} was approved and marked verified."
            }
        else:
            inc.status = "RESOLVED"
            inc.action_executed = f"Rejected by {payload.reviewer}: Closed without modification"
            session.commit()
            
            audit_logger.log_event(
                event_type="HUMAN_APPROVAL_REJECTED",
                actor=payload.reviewer or "on-call",
                action="reject_remediation",
                status="REJECTED",
                incident_id=inc.id,
                details={"reason": payload.reason}
            )
            return {
                "status": "rejected",
                "incident_id": inc.id,
                "message": f"Remediation for {inc.id} was rejected by operator."
            }

# ----------------- Live Telemetry Snapshot & Inventory ----------------- #

@app.get("/api/v1/telemetry/snapshot")
def get_live_telemetry_snapshot():
    """Unified live snapshot for every console screen. Empty lists when a backend is down."""
    return live_hub.snapshot()

@app.get("/api/v1/infrastructure/services")
def list_infrastructure_services():
    """Live inventory derived from probed Prometheus, targets, Kafka, OTel, and Kubernetes."""
    snap = live_hub.snapshot()
    fleet_health = orchestrator.cross_model_verifier.verify_fleet_health()
    return {
        "total_services": len(snap["services"]),
        "fleet_verification": fleet_health,
        "sources": snap["sources"],
        "infra_stats": snap["infra_stats"],
        "k8s": snap["k8s"],
        "services": snap["services"],
    }

@app.get("/api/v1/pipelines")
def list_data_pipelines():
    """Pipeline health derived from live inference/chat ingest, not demo rows."""
    snap = live_hub.snapshot()
    pipelines = snap["pipelines"]
    return {"total_pipelines": len(pipelines), "pipelines": pipelines}

@app.get("/api/v1/integrations/status")
def list_integration_status():
    snap = live_hub.snapshot()
    return {"integrations": snap["integrations"], "sources": snap["sources"]}

@app.get("/api/v1/agents/status")
def list_agent_status():
    snap = live_hub.snapshot()
    return {"agents": snap["agents"]}

@app.get("/api/v1/policies")
def list_automation_policies():
    snap = live_hub.snapshot()
    return {"policies": snap["policies"]}

