"""Automated Runbook Playbook Generator for AegisOps.
Synthesizes verified, auditable, and executable Bash/Python remediation scripts
tailored to specific incident domains, diagnostic root causes, and target parameters.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import datetime
import re

@dataclass
class RemediationRunbook:
    incident_id: str
    incident_title: str
    domain: str
    severity: str
    root_cause: str
    action_name: str
    parameters: Dict[str, Any]
    generated_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    bash_script: str = ""
    python_script: str = ""
    rollback_bash_script: str = ""
    verification_steps: List[str] = field(default_factory=list)
    risk_level: str = "LOW"
    dry_run_command: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "incident_title": self.incident_title,
            "domain": self.domain,
            "severity": self.severity,
            "root_cause": self.root_cause,
            "action_name": self.action_name,
            "parameters": self.parameters,
            "generated_at": self.generated_at,
            "bash_script": self.bash_script,
            "python_script": self.python_script,
            "rollback_bash_script": self.rollback_bash_script,
            "verification_steps": self.verification_steps,
            "risk_level": self.risk_level,
            "dry_run_command": self.dry_run_command
        }

class RunbookPlaybookGenerator:
    """Compiles structured incident diagnostics into ready-to-run automation playbooks."""

    def generate_runbook(
        self,
        incident_id: str,
        incident_title: str,
        domain: str,
        severity: str,
        root_cause: str,
        action_name: str,
        parameters: Dict[str, Any],
        risk_level: str = "LOW"
    ) -> RemediationRunbook:
        runbook = RemediationRunbook(
            incident_id=incident_id,
            incident_title=incident_title,
            domain=domain,
            severity=severity,
            root_cause=root_cause,
            action_name=action_name,
            parameters=parameters,
            risk_level=risk_level
        )

        if action_name == "deploy_validated_model":
            model_ver = parameters.get("version", "v1.1.0-retrained-stable")
            service_url = parameters.get("service_url", "http://localhost:8001")
            
            runbook.bash_script = f"""#!/usr/bin/env bash
# ==============================================================================
# AegisOps Runbook: Deploy Validated ML Model
# Incident ID: {incident_id} | Domain: {domain}
# Root Cause: {root_cause}
# ==============================================================================
set -euo pipefail

TARGET_URL="{service_url}"
NEW_VERSION="{model_ver}"

echo "[$(date -u +%FT%TZ)] Initiating model rollout: version=${{NEW_VERSION}}"
RESPONSE=$(curl -s -w "\\n%{{http_code}}" -X POST "${{TARGET_URL}}/admin/deploy-model?version=${{NEW_VERSION}}")
HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 200 ]; then
    echo "[$(date -u +%FT%TZ)] ✅ Model deployment succeeded: $BODY"
else
    echo "[$(date -u +%FT%TZ)] ❌ Model deployment failed with status $HTTP_CODE: $BODY" >&2
    exit 1
fi
"""
            runbook.python_script = f"""# AegisOps Automated Python Remediation Task
import requests
import sys

TARGET_URL = "{service_url}"
NEW_VERSION = "{model_ver}"

def remediate():
    print(f"Deploying candidate model: {{NEW_VERSION}} to {{TARGET_URL}}...")
    resp = requests.post(f"{{TARGET_URL}}/admin/deploy-model", params={{"version": NEW_VERSION}}, timeout=10)
    if resp.status_code == 200:
        print("✅ Deployment successful:", resp.json())
        return 0
    print(f"❌ Deployment failed: {{resp.status_code}}", file=sys.stderr)
    return 1

if __name__ == "__main__":
    sys.exit(remediate())
"""
            runbook.rollback_bash_script = f"""#!/usr/bin/env bash
# Rollback to baseline verified model
curl -s -X POST "{service_url}/admin/deploy-model?version=v1.0.0-baseline"
"""
            runbook.verification_steps = [
                f"Verify GET {service_url}/health returns HTTP 200",
                f"Confirm model metadata version equals '{model_ver}'",
                "Ensure drift score (KS-statistic) drops below 0.15 within 60s"
            ]
            runbook.dry_run_command = f"curl -s -I {service_url}/health"

        elif action_name == "switch_llm_provider":
            target_provider = parameters.get("provider", "fallback-provider-resilient")
            service_url = parameters.get("service_url", "http://localhost:8002")

            runbook.bash_script = f"""#!/usr/bin/env bash
# ==============================================================================
# AegisOps Runbook: Switch LLM Upstream Provider (Failover)
# Incident ID: {incident_id} | Domain: {domain}
# Root Cause: {root_cause}
# ==============================================================================
set -euo pipefail

TARGET_URL="{service_url}"
NEW_PROVIDER="{target_provider}"

echo "[$(date -u +%FT%TZ)] Switching LLM route to provider: ${{NEW_PROVIDER}}"
RESPONSE=$(curl -s -w "\\n%{{http_code}}" -X POST "${{TARGET_URL}}/admin/switch-provider?provider=${{NEW_PROVIDER}}")
HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" -eq 200 ]; then
    echo "[$(date -u +%FT%TZ)] ✅ Provider failover successful: $BODY"
else
    echo "[$(date -u +%FT%TZ)] ❌ Provider switch failed with HTTP $HTTP_CODE" >&2
    exit 1
fi
"""
            runbook.python_script = f"""# AegisOps LLM Upstream Failover Execution
import requests
import sys

TARGET_URL = "{service_url}"
PROVIDER = "{target_provider}"

def failover():
    print(f"Switching primary provider to: {{PROVIDER}}...")
    resp = requests.post(f"{{TARGET_URL}}/admin/switch-provider", params={{"provider": PROVIDER}}, timeout=5)
    if resp.status_code == 200:
        print("✅ Failover successful:", resp.json())
        return 0
    print(f"❌ Failover failed: {{resp.status_code}}", file=sys.stderr)
    return 1

if __name__ == "__main__":
    sys.exit(failover())
"""
            runbook.rollback_bash_script = f"""#!/usr/bin/env bash
# Rollback provider failover to primary
curl -s -X POST "{service_url}/admin/switch-provider?provider=primary-gpt-tier"
"""
            runbook.verification_steps = [
                f"Verify GET {service_url}/health returns HTTP 200",
                "Execute test synthetic prompt query against /chat/completion",
                "Verify error rate drops to 0.0% within 30s"
            ]
            runbook.dry_run_command = f"curl -s -I {service_url}/health"

        else:
            # Generic restart / reset recovery playbook
            service_url = parameters.get("service_url", "http://localhost:8001")
            runbook.bash_script = f"""#!/usr/bin/env bash
# ==============================================================================
# AegisOps Runbook: Stateless Service Recycle & Reset
# Incident ID: {incident_id}
# ==============================================================================
set -euo pipefail

TARGET_URL="{service_url}"
echo "[$(date -u +%FT%TZ)] Executing service purge & recycle on ${{TARGET_URL}}..."
curl -s -X POST "${{TARGET_URL}}/admin/reset"
echo "[$(date -u +%FT%TZ)] ✅ Service state reset completed."
"""
            runbook.python_script = f"""import requests
requests.post("{service_url}/admin/reset", timeout=5)
print("Service state recycled.")
"""
            runbook.rollback_bash_script = f"# No rollback necessary for stateless recycle."
            runbook.verification_steps = [f"Check {service_url}/health"]
            runbook.dry_run_command = f"curl -s -I {service_url}/health"

        return runbook
