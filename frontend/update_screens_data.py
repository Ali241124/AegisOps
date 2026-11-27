"""Rebuild screensData.json from the cleaned frontend/static/screens directory."""
import os
import json

SCREENS_DIR = os.path.join('frontend', 'static', 'screens')

ROUTE_MAP = {
    'overview': ('overview.html', 'Operations Overview', 'dashboard'),
    'infrastructure': ('infrastructure.html', 'Infrastructure Observability', 'monitoring'),
    'incidents': ('incidents.html', 'Incident Management', 'crisis_alert'),
    'investigation': ('investigation.html', 'AI Investigation Center', 'troubleshoot'),
    'orchestration': ('orchestration.html', 'Multi-Agent Orchestration', 'hub'),
    'remediation': ('remediation.html', 'Autonomous Remediation', 'healing'),
    'ml_monitoring': ('ml_monitoring.html', 'ML Model Monitoring', 'model_training'),
    'llm_observability': ('llm_observability.html', 'LLM Observability', 'neurology'),
    'pipeline': ('pipeline.html', 'Data Pipeline Monitoring', 'account_tree'),
    'chaos': ('chaos.html', 'Chaos Engineering', 'bolt'),
    'memory': ('memory.html', 'Incident Intelligence & Memory', 'memory'),
    'experiments': ('experiments.html', 'Experiments & Evaluation', 'science'),
    'audit_security': ('audit_security.html', 'Audit Logs & Security', 'receipt_long'),
    'integrations': ('integrations.html', 'Integrations Center', 'extension'),
    'settings': ('settings.html', 'Settings & Configuration', 'settings')
}

screens_data = {}
for key, (filename, title, icon) in ROUTE_MAP.items():
    filepath = os.path.join(SCREENS_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            html = f.read()
        screens_data[key] = {
            'title': title,
            'icon': icon,
            'filename': filename,
            'html': html
        }

out_path = os.path.join('frontend', 'src', 'data', 'screensData.json')
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(screens_data, f, ensure_ascii=False)

print(f"Updated {out_path} with {len(screens_data)} cleanly compiled screens.")
