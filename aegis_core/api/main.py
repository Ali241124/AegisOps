"""AegisOps Platform Application Entrypoint & React Single Page Application (SPA) Server."""
import os
from fastapi import FastAPI
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from aegis_core.core.config import settings
from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator
from aegis_core.monitoring.daemon import AutonomousMonitoringDaemon

app = FastAPI(
    title=settings.APP_NAME,
    version="0.4.0",
    description="Autonomous Closed-Loop Incident Remediation & Self-Healing ML Platform"
)

# Instantiate global orchestrator & background monitoring daemon
orchestrator = IncidentSupervisorOrchestrator()
monitoring_daemon = AutonomousMonitoringDaemon(orchestrator=orchestrator, poll_interval_sec=5.0)

# Paths for static assets and React production build
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
REACT_DIST_DIR = os.path.join(BASE_DIR, "frontend", "dist")
STATIC_SCREENS_DIR = os.path.join(BASE_DIR, "frontend", "static", "screens")

# Mount React static assets (JS, CSS)
if os.path.exists(os.path.join(REACT_DIST_DIR, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(REACT_DIST_DIR, "assets")), name="assets")

# Mount raw screens for compatibility / direct iframe rendering
if os.path.exists(STATIC_SCREENS_DIR):
    app.mount("/static/screens", StaticFiles(directory=STATIC_SCREENS_DIR), name="screens")

@app.on_event("startup")
def startup_event():
    monitoring_daemon.start()

@app.on_event("shutdown")
def shutdown_event():
    monitoring_daemon.stop()

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "autonomous_daemon_running": monitoring_daemon.is_running
    }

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

@app.get("/", include_in_schema=False)
def serve_react_root():
    """Serves the compiled React App bundle."""
    index_path = os.path.join(REACT_DIST_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return RedirectResponse(url="/screens/overview.html")

@app.get("/dashboard", include_in_schema=False)
def serve_dashboard():
    """Aliases /dashboard directly to the React application."""
    index_path = os.path.join(REACT_DIST_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return RedirectResponse(url="/screens/overview.html")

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

# Top-level friendly route aliases e.g. /overview, /chaos, /incidents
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
    """Returns list of active and resolved incidents."""
    return {
        "total_incidents": len(monitoring_daemon.incident_history),
        "incidents": monitoring_daemon.incident_history
    }

@app.post("/api/v1/incidents/evaluate-now")
def evaluate_now():
    """Manually triggers an immediate evaluation and self-healing sweep."""
    new_incidents = monitoring_daemon.poll_once()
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
