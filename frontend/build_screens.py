"""Build script to organize, link, and package all 15 AegisOps screens for production serving."""
import os
import re

SCREEN_DIRS = sorted([
    d for d in os.listdir('stitch_aegisops_autonomous_command_center')
    if os.path.isdir(os.path.join('stitch_aegisops_autonomous_command_center', d))
])

TARGET_DIR = os.path.join('frontend', 'static', 'screens')
os.makedirs(TARGET_DIR, exist_ok=True)

ROUTE_MAP = {
    'operations_overview': 'overview.html',
    'infrastructure_observability': 'infrastructure.html',
    'incident_management': 'incidents.html',
    'ai_investigation_center': 'investigation.html',
    'autonomous_remediation': 'remediation.html',
    'multi_agent_orchestration': 'orchestration.html',
    'ml_model_monitoring': 'ml_monitoring.html',
    'llm_observability': 'llm_observability.html',
    'data_pipeline_monitoring': 'pipeline.html',
    'chaos_engineering': 'chaos.html',
    'incident_intelligence_memory': 'memory.html',
    'experiments_evaluation': 'experiments.html',
    'audit_logs_security': 'audit_security.html',
    'integrations_center': 'integrations.html',
    'settings_configuration': 'settings.html'
}

# Mapping labels to their corresponding page file
LABEL_TO_ROUTE = {
    'overview': 'overview.html',
    'operations overview': 'overview.html',
    'infrastructure': 'infrastructure.html',
    'infrastructure monitoring': 'infrastructure.html',
    'infrastructure observability': 'infrastructure.html',
    'incident management': 'incidents.html',
    'incidents': 'incidents.html',
    'ai investigation': 'investigation.html',
    'ai investigation center': 'investigation.html',
    'autonomous remediation': 'remediation.html',
    'remediation': 'remediation.html',
    'multi-agent orchestration': 'orchestration.html',
    'multi agent orchestration': 'orchestration.html',
    'orchestration': 'orchestration.html',
    'ml model monitoring': 'ml_monitoring.html',
    'ml monitoring': 'ml_monitoring.html',
    'llm observability': 'llm_observability.html',
    'data pipeline monitoring': 'pipeline.html',
    'data pipeline': 'pipeline.html',
    'chaos engineering': 'chaos.html',
    'chaos': 'chaos.html',
    'incident intelligence': 'memory.html',
    'incident intelligence & memory': 'memory.html',
    'memory': 'memory.html',
    'experiments & evaluation': 'experiments.html',
    'experiments': 'experiments.html',
    'audit logs & security': 'audit_security.html',
    'audit & security': 'audit_security.html',
    'integrations': 'integrations.html',
    'integrations center': 'integrations.html',
    'settings & configuration': 'settings.html',
    'settings': 'settings.html'
}

def process_screen(dir_name):
    src_file = os.path.join('stitch_aegisops_autonomous_command_center', dir_name, 'code.html')
    if not os.path.exists(src_file):
        return None
    with open(src_file, 'r', encoding='utf-8') as f:
        html = f.read()

    # Normalize relative links across screens
    html = re.sub(r'href=[\'"][^\'"]*OperationsOverview\.html[\'"]', 'href="overview.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*operations-overview[^\'"]*[\'"]', 'href="overview.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*IncidentManagement\.html[\'"]', 'href="incidents.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*incident-management[^\'"]*[\'"]', 'href="incidents.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*AIInvestigationCenter\.html[\'"]', 'href="investigation.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*ai-investigation[^\'"]*[\'"]', 'href="investigation.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*AutonomousRemediation\.html[\'"]', 'href="remediation.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*autonomous-remediation[^\'"]*[\'"]', 'href="remediation.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*MultiAgentOrchestration\.html[\'"]', 'href="orchestration.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*multi-agent[^\'"]*[\'"]', 'href="orchestration.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*MLModelMonitoring\.html[\'"]', 'href="ml_monitoring.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*ml-model[^\'"]*[\'"]', 'href="ml_monitoring.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*LLMObservability\.html[\'"]', 'href="llm_observability.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*llm-observability[^\'"]*[\'"]', 'href="llm_observability.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*DataPipelineMonitoring\.html[\'"]', 'href="pipeline.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*data-pipeline[^\'"]*[\'"]', 'href="pipeline.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*ChaosEngineering\.html[\'"]', 'href="chaos.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*chaos-engineering[^\'"]*[\'"]', 'href="chaos.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*IncidentIntelligence(?:Memory)?\.html[\'"]', 'href="memory.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*incident-intelligence[^\'"]*[\'"]', 'href="memory.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*ExperimentsEvaluation\.html[\'"]', 'href="experiments.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*experiments[^\'"]*[\'"]', 'href="experiments.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*AuditLogsSecurity\.html[\'"]', 'href="audit_security.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*audit-logs[^\'"]*[\'"]', 'href="audit_security.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*IntegrationsCenter\.html[\'"]', 'href="integrations.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*integrations[^\'"]*[\'"]', 'href="integrations.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*SettingsConfiguration\.html[\'"]', 'href="settings.html"', html, flags=re.I)
    html = re.sub(r'href=[\'"][^\'"]*settings[^\'"]*[\'"]', 'href="settings.html"', html, flags=re.I)

    # Route #infrastructure or #chaos anchors
    html = html.replace('href="#infrastructure"', 'href="infrastructure.html"')
    html = html.replace('href="#chaos"', 'href="chaos.html"')

    # Inject a live top toast/sync badge script so user sees live API state across screens
    live_script = """
    <script>
    // Live AegisOps Real-Time Backend Status Indicator
    window.addEventListener('DOMContentLoaded', () => {
        const checkStatus = async () => {
            try {
                const res = await fetch('/health');
                const data = await res.json();
                const indicator = document.getElementById('live-status-pill');
                if (indicator) {
                    indicator.innerText = data.status === 'healthy' ? 'AUTONOMOUS ACTIVE' : 'SYSTEM DEGRADED';
                }
            } catch (e) {}
        };
        checkStatus();
        setInterval(checkStatus, 5000);
    });
    </script>
    """
    if '</body>' in html:
        html = html.replace('</body>', f'{live_script}\n</body>')

    out_file = os.path.join(TARGET_DIR, ROUTE_MAP[dir_name])
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(html)
    return ROUTE_MAP[dir_name]

if __name__ == '__main__':
    print("Processing and compiling all 15 screens...")
    for d in SCREEN_DIRS:
        res = process_screen(d)
        print(f" -> Rendered {d} => {res}")
    print("Done! All 15 screens compiled into frontend/static/screens/")
