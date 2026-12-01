"""Autonomous Runbook Generator.

Generates executable runbooks directly from incident evidence and verified remediations,
with formal review workflows (DRAFT -> IN_REVIEW -> APPROVED -> DEPRECATED),
knowledge base storage, and step-by-step execution capabilities.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import json


class RunbookStatus(str, Enum):
    """Lifecycle status of a runbook."""
    DRAFT = "draft"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    DEPRECATED = "deprecated"


class StepType(str, Enum):
    """Type of runbook execution step."""
    PRE_CHECK = "pre_check"
    DIAGNOSTIC = "diagnostic"
    REMEDIATION = "remediation"
    POST_CHECK = "post_check"
    NOTIFY = "notify"


@dataclass
class RunbookStep:
    """A single executable step in a runbook."""
    id: str = field(default_factory=lambda: f"step-{uuid.uuid4().hex[:8]}")
    title: str = ""
    description: str = ""
    step_type: StepType = StepType.REMEDIATION
    command_type: str = "k8s"  # k8s, bash, sql, http, python
    command_template: str = ""
    expected_output_pattern: Optional[str] = None
    timeout_seconds: int = 60
    allow_failure: bool = False
    retry_count: int = 3
    parameters: Dict[str, Any] = field(default_factory=dict)

    def render_command(self, params: Dict[str, Any]) -> str:
        """Render command template with provided runtime parameters."""
        cmd = self.command_template
        for k, v in {**self.parameters, **params}.items():
            cmd = cmd.replace(f"${{{k}}}", str(v)).replace(f"${k}", str(v))
        return cmd

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "step_type": self.step_type.value if isinstance(self.step_type, StepType) else str(self.step_type),
            "command_type": self.command_type,
            "command_template": self.command_template,
            "timeout_seconds": self.timeout_seconds,
            "retry_count": self.retry_count,
            "parameters": self.parameters,
        }


@dataclass
class ExecutableRunbook:
    """An executable runbook with review status and lifecycle management."""
    id: str = field(default_factory=lambda: f"rb-{uuid.uuid4().hex[:8]}")
    title: str = ""
    description: str = ""
    incident_type: str = ""
    domain: str = ""
    version: str = "1.0.0"
    status: RunbookStatus = RunbookStatus.DRAFT
    author: str = "Autonomous Runbook Generator"
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    steps: List[RunbookStep] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    success_count: int = 0
    failure_count: int = 0
    last_executed_at: Optional[datetime] = None

    def add_step(self, step: RunbookStep) -> None:
        """Add a step to the runbook."""
        self.steps.append(step)
        self.updated_at = datetime.utcnow()

    def submit_for_review(self) -> None:
        """Submit draft runbook for review."""
        if self.status == RunbookStatus.DRAFT:
            self.status = RunbookStatus.IN_REVIEW
            self.updated_at = datetime.utcnow()

    def approve(self, reviewer: str) -> None:
        """Approve runbook for automated execution."""
        self.status = RunbookStatus.APPROVED
        self.reviewed_by = reviewer
        self.reviewed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def reject(self, reviewer: str, reason: str) -> None:
        """Reject runbook."""
        self.status = RunbookStatus.REJECTED
        self.reviewed_by = reviewer
        self.reviewed_at = datetime.utcnow()
        self.description += f"\n[REJECTED: {reason}]"
        self.updated_at = datetime.utcnow()

    def deprecate(self, reason: str = "") -> None:
        """Deprecate runbook."""
        self.status = RunbookStatus.DEPRECATED
        self.updated_at = datetime.utcnow()

    def record_execution(self, success: bool) -> None:
        """Record execution outcome statistics."""
        if success:
            self.success_count += 1
        else:
            self.failure_count += 1
        self.last_executed_at = datetime.utcnow()

    def to_markdown(self) -> str:
        """Export runbook as Markdown document."""
        lines = [
            f"# Runbook: {self.title}",
            f"**ID:** {self.id} | **Version:** {self.version} | **Status:** {self.status.value.upper()}",
            f"**Domain:** {self.domain} | **Incident Type:** {self.incident_type}",
            f"**Author:** {self.author} | **Tags:** {', '.join(self.tags)}",
        ]

        if self.reviewed_by:
            lines.append(f"**Reviewed By:** {self.reviewed_by} on {self.reviewed_at.isoformat() if self.reviewed_at else 'N/A'}")

        lines.extend([
            "",
            "## Description",
            self.description,
            "",
            "## Execution Steps",
        ])

        for i, step in enumerate(self.steps, 1):
            lines.extend([
                f"### Step {i}: {step.title} ({step.step_type.value.upper()})",
                f"*{step.description}*",
                "```bash",
                step.command_template,
                "```",
                f"- **Command Type:** `{step.command_type}`",
                f"- **Timeout:** {step.timeout_seconds}s | **Retries:** {step.retry_count}",
                "",
            ])

        lines.extend([
            "## Performance History",
            f"- **Success Count:** {self.success_count}",
            f"- **Failure Count:** {self.failure_count}",
            f"- **Success Rate:** {(self.success_count / (self.success_count + self.failure_count) * 100) if (self.success_count + self.failure_count) > 0 else 0:.1f}%",
            f"- **Last Executed:** {self.last_executed_at.isoformat() if self.last_executed_at else 'Never'}",
        ])

        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "incident_type": self.incident_type,
            "domain": self.domain,
            "version": self.version,
            "status": self.status.value if isinstance(self.status, RunbookStatus) else str(self.status),
            "author": self.author,
            "reviewed_by": self.reviewed_by,
            "reviewed_at": self.reviewed_at.isoformat() if self.reviewed_at else None,
            "tags": self.tags,
            "steps": [s.to_dict() for s in self.steps],
            "success_count": self.success_count,
            "failure_count": self.failure_count,
            "last_executed_at": self.last_executed_at.isoformat() if self.last_executed_at else None,
        }


class RunbookGenerator:
    """Generates reusable runbooks from incident evidence and remediation actions."""

    def __init__(self):
        self.knowledge_base: Dict[str, ExecutableRunbook] = {}

    def generate_from_incident(
        self,
        incident: Dict[str, Any],
        evidence_items: Optional[List[Dict[str, Any]]] = None,
        remediation_action: Optional[str] = None,
        remediation_params: Optional[Dict[str, Any]] = None,
    ) -> ExecutableRunbook:
        """Generate a runbook automatically from an incident and its resolution."""

        domain = incident.get("domain", "GENERAL")
        severity = incident.get("severity", "MEDIUM")
        root_cause = incident.get("root_cause", "Incident Resolution")
        action = remediation_action or incident.get("action_executed", "restart_pod")
        params = remediation_params or incident.get("remediation_plan", {}).get("parameters", {})

        runbook = ExecutableRunbook(
            title=f"Automated Recovery: {domain} - {root_cause[:50]}",
            description=f"Auto-generated runbook from incident {incident.get('id', 'N/A')}. Root Cause: {root_cause}",
            incident_type=root_cause,
            domain=domain,
            tags=[domain.lower(), action.lower(), severity.lower(), "auto_generated"],
        )

        # Step 1: Pre-check step (Health & Status Check)
        runbook.add_step(RunbookStep(
            title="Pre-Execution Service Health Check",
            description="Verify current service status and target pod availability before remediation",
            step_type=StepType.PRE_CHECK,
            command_type="k8s",
            command_template="kubectl get pods -n ${namespace} -l app=${service_name} -o jsonpath='{.items[*].status.phase}'",
            parameters={"namespace": params.get("namespace", "production"), "service_name": params.get("service_name", "app")},
        ))

        # Step 2: Diagnostic evidence gather step
        runbook.add_step(RunbookStep(
            title="Collect Diagnostic Logs & Metrics Snapshot",
            description="Snapshot current error logs prior to remediation execution",
            step_type=StepType.DIAGNOSTIC,
            command_type="k8s",
            command_template="kubectl logs -n ${namespace} -l app=${service_name} --tail=100 --prefix=true",
            parameters={"namespace": params.get("namespace", "production"), "service_name": params.get("service_name", "app")},
        ))

        # Step 3: Main Remediation Step
        if "restart" in action.lower() or action == "restart_pod":
            runbook.add_step(RunbookStep(
                title="Perform Graceful Restart of Service Workloads",
                description="Trigger rollout restart for target Kubernetes deployment",
                step_type=StepType.REMEDIATION,
                command_type="k8s",
                command_template="kubectl rollout restart deployment/${service_name} -n ${namespace}",
                parameters={"namespace": params.get("namespace", "production"), "service_name": params.get("service_name", "app")},
            ))
        elif "rollback" in action.lower() or action == "rollback_deployment":
            runbook.add_step(RunbookStep(
                title="Execute Version Rollback",
                description="Roll back target deployment to previous stable revision",
                step_type=StepType.REMEDIATION,
                command_type="k8s",
                command_template="kubectl rollout undo deployment/${service_name} -n ${namespace} --to-revision=${target_revision}",
                parameters={
                    "namespace": params.get("namespace", "production"),
                    "service_name": params.get("service_name", "app"),
                    "target_revision": params.get("target_revision", "0"),
                },
            ))
        elif "scale" in action.lower() or action == "scale_replicas":
            runbook.add_step(RunbookStep(
                title="Adjust Replica Scale",
                description="Scale replica count to absorb load burst",
                step_type=StepType.REMEDIATION,
                command_type="k8s",
                command_template="kubectl scale deployment/${service_name} -n ${namespace} --replicas=${replicas}",
                parameters={
                    "namespace": params.get("namespace", "production"),
                    "service_name": params.get("service_name", "app"),
                    "replicas": params.get("target_replicas", 5),
                },
            ))
        else:
            runbook.add_step(RunbookStep(
                title=f"Execute Remediation: {action}",
                description=f"Execute custom remediation action: {action}",
                step_type=StepType.REMEDIATION,
                command_type="bash",
                command_template=f"aegis-cli execute-remediation --action={action} --service=${{service_name}}",
                parameters={"service_name": params.get("service_name", "app")},
            ))

        # Step 4: Post-Execution Recovery Verification Check
        runbook.add_step(RunbookStep(
            title="Post-Remediation Verification",
            description="Verify deployment status rollout complete and health probes passing",
            step_type=StepType.POST_CHECK,
            command_type="k8s",
            command_template="kubectl rollout status deployment/${service_name} -n ${namespace} --timeout=120s",
            parameters={"namespace": params.get("namespace", "production"), "service_name": params.get("service_name", "app")},
        ))

        # Save to knowledge base
        self.knowledge_base[runbook.id] = runbook

        return runbook

    def search_knowledge_base(
        self,
        domain: Optional[str] = None,
        incident_type: Optional[str] = None,
        tags: Optional[List[str]] = None,
        status: Optional[RunbookStatus] = None,
    ) -> List[ExecutableRunbook]:
        """Search stored runbooks in the knowledge base."""
        results = list(self.knowledge_base.values())

        if domain:
            results = [r for r in results if r.domain.lower() == domain.lower()]
        if incident_type:
            results = [r for r in results if incident_type.lower() in r.incident_type.lower()]
        if status:
            results = [r for r in results if r.status == status]
        if tags:
            results = [
                r for r in results
                if any(tag.lower() in [t.lower() for t in r.tags] for tag in tags)
            ]

        return results

    def get_runbook(self, runbook_id: str) -> Optional[ExecutableRunbook]:
        """Get runbook by ID."""
        return self.knowledge_base.get(runbook_id)