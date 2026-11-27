"""AegisOps Platform Application Entrypoint & SRE Observability API."""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from aegis_core.core.config import settings
from aegis_core.agents.orchestrator import IncidentSupervisorOrchestrator
from aegis_core.monitoring.daemon import AutonomousMonitoringDaemon
from aegis_core.core.schema import IncidentRecord

app = FastAPI(
    title=settings.APP_NAME,
    version="0.2.0",
    description="Autonomous Closed-Loop Incident Remediation & Self-Healing ML Platform"
)

# Instantiate global orchestrator & background monitoring daemon
orchestrator = IncidentSupervisorOrchestrator()
monitoring_daemon = AutonomousMonitoringDaemon(orchestrator=orchestrator, poll_interval_sec=5.0)

@app.on_event("startup")
def startup_event():
    # Start autonomous background monitoring daemon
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

@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard_html():
    """Self-contained SRE Live Command Dashboard."""
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>AegisOps | Autonomous AI SRE Command Center</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 24px; }
            .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 16px; margin-bottom: 24px; }
            .title { font-size: 24px; font-weight: bold; color: #38bdf8; }
            .badge { background: #10b981; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 12px; }
            .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 24px; }
            .card { background: #1e293b; padding: 20px; border-radius: 8px; border: 1px solid #334155; }
            .card-title { font-size: 14px; color: #94a3b8; text-transform: uppercase; margin-bottom: 8px; }
            .card-value { font-size: 28px; font-weight: bold; color: #f8fafc; }
            .table-container { background: #1e293b; border-radius: 8px; border: 1px solid #334155; overflow: hidden; }
            table { width: 100%; border-collapse: collapse; text-align: left; font-size: 14px; }
            th { background: #0f172a; padding: 12px 16px; color: #94a3b8; border-bottom: 1px solid #334155; }
            td { padding: 12px 16px; border-bottom: 1px solid #334155; }
            .status-RESOLVED { color: #34d399; font-weight: bold; }
            .status-INVESTIGATING { color: #fbbf24; font-weight: bold; }
            .btn { background: #0284c7; color: white; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; }
            .btn:hover { background: #0369a1; }
        </style>
    </head>
    <body>
        <div class="header">
            <div>
                <div class="title">🛡️ AegisOps Command Center</div>
                <div style="color: #94a3b8; font-size: 14px; margin-top: 4px;">Autonomous Agentic AI + AIOps + LLMOps + MLOps</div>
            </div>
            <div>
                <span class="badge">SYSTEM LIVE & AUTONOMOUS</span>
                <button class="btn" style="margin-left: 12px;" onclick="fetchData()">Refresh</button>
            </div>
        </div>

        <div class="grid">
            <div class="card">
                <div class="card-title">Active Monitored Services</div>
                <div class="card-value">2</div>
            </div>
            <div class="card">
                <div class="card-title">Incidents Remediated</div>
                <div class="card-value" id="inc-count">0</div>
            </div>
            <div class="card">
                <div class="card-title">Semantic Memory Experience</div>
                <div class="card-value" id="mem-count">0</div>
            </div>
        </div>

        <div class="table-container">
            <table>
                <thead>
                    <tr>
                        <th>Incident ID</th>
                        <th>Domain</th>
                        <th>Severity</th>
                        <th>Status</th>
                        <th>Root Cause Diagnosis</th>
                        <th>Action Executed</th>
                        <th>Verification</th>
                    </tr>
                </thead>
                <tbody id="incidents-body">
                    <tr><td colspan="7" style="text-align: center; color: #94a3b8;">No incidents active. System fully healthy.</td></tr>
                </tbody>
            </table>
        </div>

        <script>
            async function fetchData() {
                try {
                    const resInc = await fetch('/api/v1/incidents');
                    const incData = await resInc.json();
                    document.getElementById('inc-count').innerText = incData.total_incidents || 0;

                    const resMem = await fetch('/api/v1/memory');
                    const memData = await resMem.json();
                    document.getElementById('mem-count').innerText = memData.total_memory_records || 0;

                    const tbody = document.getElementById('incidents-body');
                    if (incData.incidents && incData.incidents.length > 0) {
                        tbody.innerHTML = incData.incidents.map(inc => `
                            <tr>
                                <td><b>${inc.id}</b></td>
                                <td>${inc.domain}</td>
                                <td><span style="color: ${inc.severity === 'HIGH' ? '#f87171' : '#38bdf8'}">${inc.severity}</span></td>
                                <td class="status-${inc.status}">${inc.status}</td>
                                <td>${inc.root_cause || 'N/A'}</td>
                                <td><code>${inc.action_executed || 'None'}</code></td>
                                <td>${inc.verification_passed ? '✅ Passed' : '❌ Failed'}</td>
                            </tr>
                        `).join('');
                    } else {
                        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; color: #94a3b8;">No incidents active. System fully healthy.</td></tr>';
                    }
                } catch(e) {
                    console.error(e);
                }
            }
            fetchData();
            setInterval(fetchData, 4000);
        </script>
    </body>
    </html>
    """
