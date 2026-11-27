"""Fixes all broken links, anchors, and relative paths across all 15 screens.
Replaces any '../' or '#...' sidebar hrefs with exact, working URLs.
"""
import os
import glob
import re

SCREENS_DIR = os.path.join('frontend', 'static', 'screens')

# Full master replacement map for all sidebar targets
LINK_REPLACEMENTS = {
    # Relative or old path patterns
    r'href=[\x22\x27][^\x22\x27]*OperationsOverview\.html[\x22\x27]': 'href="overview.html"',
    r'href=[\x22\x27][^\x22\x27]*operations-overview[^\x22\x27]*[\x22\x27]': 'href="overview.html"',
    
    r'href=[\x22\x27][^\x22\x27]*InfrastructureMonitoring\.html[\x22\x27]': 'href="infrastructure.html"',
    r'href=[\x22\x27][^\x22\x27]*infrastructure-monitoring[^\x22\x27]*[\x22\x27]': 'href="infrastructure.html"',
    r'href=[\x22\x27]#infrastructure[\x22\x27]': 'href="infrastructure.html"',
    
    r'href=[\x22\x27][^\x22\x27]*IncidentManagement\.html[\x22\x27]': 'href="incidents.html"',
    r'href=[\x22\x27][^\x22\x27]*incident-management[^\x22\x27]*[\x22\x27]': 'href="incidents.html"',
    
    r'href=[\x22\x27][^\x22\x27]*AIInvestigationCenter\.html[\x22\x27]': 'href="investigation.html"',
    r'href=[\x22\x27][^\x22\x27]*ai-investigation[^\x22\x27]*[\x22\x27]': 'href="investigation.html"',
    
    r'href=[\x22\x27][^\x22\x27]*AgentOrchestration\.html[\x22\x27]': 'href="orchestration.html"',
    r'href=[\x22\x27][^\x22\x27]*MultiAgentOrchestration\.html[\x22\x27]': 'href="orchestration.html"',
    r'href=[\x22\x27][^\x22\x27]*agent-orchestration[^\x22\x27]*[\x22\x27]': 'href="orchestration.html"',
    r'href=[\x22\x27][^\x22\x27]*multi-agent[^\x22\x27]*[\x22\x27]': 'href="orchestration.html"',
    
    r'href=[\x22\x27][^\x22\x27]*RemediationCenter\.html[\x22\x27]': 'href="remediation.html"',
    r'href=[\x22\x27][^\x22\x27]*AutonomousRemediation\.html[\x22\x27]': 'href="remediation.html"',
    r'href=[\x22\x27][^\x22\x27]*remediation-center[^\x22\x27]*[\x22\x27]': 'href="remediation.html"',
    r'href=[\x22\x27][^\x22\x27]*autonomous-remediation[^\x22\x27]*[\x22\x27]': 'href="remediation.html"',
    r'href=[\x22\x27]#remediation[\x22\x27]': 'href="remediation.html"',
    
    r'href=[\x22\x27][^\x22\x27]*MLModelMonitoring\.html[\x22\x27]': 'href="ml_monitoring.html"',
    r'href=[\x22\x27][^\x22\x27]*ml-model[^\x22\x27]*[\x22\x27]': 'href="ml_monitoring.html"',
    r'href=[\x22\x27]#ml-monitoring[\x22\x27]': 'href="ml_monitoring.html"',
    
    r'href=[\x22\x27][^\x22\x27]*LLMObservability\.html[\x22\x27]': 'href="llm_observability.html"',
    r'href=[\x22\x27][^\x22\x27]*llm-observability[^\x22\x27]*[\x22\x27]': 'href="llm_observability.html"',
    
    r'href=[\x22\x27][^\x22\x27]*DataPipelineMonitoring\.html[\x22\x27]': 'href="pipeline.html"',
    r'href=[\x22\x27][^\x22\x27]*data-pipeline[^\x22\x27]*[\x22\x27]': 'href="pipeline.html"',
    r'href=[\x22\x27]#pipelines[\x22\x27]': 'href="pipeline.html"',
    
    r'href=[\x22\x27][^\x22\x27]*IncidentIntelligence(?:Memory)?\.html[\x22\x27]': 'href="memory.html"',
    r'href=[\x22\x27][^\x22\x27]*incident-intelligence[^\x22\x27]*[\x22\x27]': 'href="memory.html"',
    r'href=[\x22\x27]#memory[\x22\x27]': 'href="memory.html"',
    
    r'href=[\x22\x27][^\x22\x27]*ChaosEngineering\.html[\x22\x27]': 'href="chaos.html"',
    r'href=[\x22\x27][^\x22\x27]*chaos-engineering[^\x22\x27]*[\x22\x27]': 'href="chaos.html"',
    r'href=[\x22\x27]#chaos[\x22\x27]': 'href="chaos.html"',
    
    r'href=[\x22\x27][^\x22\x27]*ExperimentsEvaluation\.html[\x22\x27]': 'href="experiments.html"',
    r'href=[\x22\x27][^\x22\x27]*experiments[^\x22\x27]*[\x22\x27]': 'href="experiments.html"',
    
    r'href=[\x22\x27][^\x22\x27]*AuditLogsSecurity\.html[\x22\x27]': 'href="audit_security.html"',
    r'href=[\x22\x27][^\x22\x27]*audit-logs[^\x22\x27]*[\x22\x27]': 'href="audit_security.html"',
    r'href=[\x22\x27]#audit[\x22\x27]': 'href="audit_security.html"',
    
    r'href=[\x22\x27][^\x22\x27]*IntegrationsCenter\.html[\x22\x27]': 'href="integrations.html"',
    r'href=[\x22\x27][^\x22\x27]*integrations[^\x22\x27]*[\x22\x27]': 'href="integrations.html"',
    
    r'href=[\x22\x27][^\x22\x27]*SettingsConfiguration\.html[\x22\x27]': 'href="settings.html"',
    r'href=[\x22\x27][^\x22\x27]*settings[^\x22\x27]*[\x22\x27]': 'href="settings.html"'
}

def clean_all_screens():
    files = glob.glob(os.path.join(SCREENS_DIR, '*.html'))
    print(f"Cleaning links across {len(files)} screens...")
    for fpath in files:
        with open(fpath, 'r', encoding='utf-8') as f:
            content = f.read()

        for pattern, replacement in LINK_REPLACEMENTS.items():
            content = re.sub(pattern, replacement, content, flags=re.I)

        with open(fpath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f" -> Cleaned: {os.path.basename(fpath)}")

if __name__ == '__main__':
    clean_all_screens()
