"""Multi-modal Incident Investigation Engine.

Builds evidence timelines from multiple data sources and maps observations
to root-cause hypotheses with confidence scoring.
"""
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import json


class EvidenceType(str, Enum):
    """Types of evidence that can be collected during investigation."""
    APPLICATION_LOGS = "application_logs"
    SYSTEM_METRICS = "system_metrics"
    DISTRIBUTED_TRACES = "distributed_traces"
    CONFIGURATION_FILES = "configuration_files"
    DEPLOYMENT_METADATA = "deployment_metadata"
    ERROR_SCREENSHOTS = "error_screenshots"
    MODEL_EVALUATION_REPORTS = "model_evaluation_reports"
    PIPELINE_EXECUTION_RESULTS = "pipeline_execution_results"


@dataclass
class EvidenceItem:
    """A single piece of evidence collected during investigation."""
    id: str = field(default_factory=lambda: f"ev-{uuid.uuid4().hex[:8]}")
    evidence_type: EvidenceType = EvidenceType.APPLICATION_LOGS
    source: str = ""  # e.g., "kubernetes", "prometheus", "jaeger", "gitops"
    timestamp: datetime = field(default_factory=datetime.utcnow)
    raw_data: Any = None
    parsed_observations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    verified: bool = False  # True if verified fact, False if AI-generated hypothesis
    tags: List[str] = field(default_factory=list)


@dataclass
class RootCauseHypothesis:
    """A root-cause hypothesis with supporting evidence."""
    id: str = field(default_factory=lambda: f"hyp-{uuid.uuid4().hex[:8]}")
    title: str = ""
    description: str = ""
    confidence: float = 0.0  # 0.0 to 1.0
    supporting_evidence_ids: List[str] = field(default_factory=list)
    contradicting_evidence_ids: List[str] = field(default_factory=list)
    category: str = ""  # e.g., "code_regression", "config_drift", "dependency_failure", "resource_exhaustion"
    verified: bool = False  # True if confirmed by remediation outcome
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class InvestigationTimeline:
    """Timeline of evidence and hypotheses during investigation."""
    incident_id: str
    evidence_items: List[EvidenceItem] = field(default_factory=list)
    hypotheses: List[RootCauseHypothesis] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    status: str = "IN_PROGRESS"  # IN_PROGRESS, COMPLETED, ARCHIVED
    final_root_cause: Optional[str] = None

    def add_evidence(self, evidence: EvidenceItem) -> None:
        """Add evidence to timeline."""
        self.evidence_items.append(evidence)
        self.updated_at = datetime.utcnow()

    def add_hypothesis(self, hypothesis: RootCauseHypothesis) -> None:
        """Add hypothesis to timeline."""
        self.hypotheses.append(hypothesis)
        self.updated_at = datetime.utcnow()

    def get_evidence_by_type(self, evidence_type: EvidenceType) -> List[EvidenceItem]:
        """Get all evidence items of a specific type."""
        return [e for e in self.evidence_items if e.evidence_type == evidence_type]

    def get_verified_evidence(self) -> List[EvidenceItem]:
        """Get only verified (fact-based) evidence."""
        return [e for e in self.evidence_items if e.verified]

    def get_hypothesis_support(self, hypothesis_id: str) -> List[EvidenceItem]:
        """Get evidence supporting a specific hypothesis."""
        hypothesis = next((h for h in self.hypotheses if h.id == hypothesis_id), None)
        if not hypothesis:
            return []
        return [e for e in self.evidence_items if e.id in hypothesis.supporting_evidence_ids]

    def to_dict(self) -> Dict[str, Any]:
        """Convert timeline to dictionary for serialization."""
        return {
            "incident_id": self.incident_id,
            "status": self.status,
            "final_root_cause": self.final_root_cause,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "evidence_count": len(self.evidence_items),
            "verified_evidence_count": len(self.get_verified_evidence()),
            "hypothesis_count": len(self.hypotheses),
            "evidence_items": [
                {
                    "id": e.id,
                    "type": e.evidence_type.value,
                    "source": e.source,
                    "timestamp": e.timestamp.isoformat(),
                    "observations": e.parsed_observations,
                    "verified": e.verified,
                    "tags": e.tags,
                }
                for e in self.evidence_items
            ],
            "hypotheses": [
                {
                    "id": h.id,
                    "title": h.title,
                    "description": h.description,
                    "confidence": h.confidence,
                    "supporting_evidence_count": len(h.supporting_evidence_ids),
                    "contradicting_evidence_count": len(h.contradicting_evidence_ids),
                    "category": h.category,
                    "verified": h.verified,
                    "created_at": h.created_at.isoformat(),
                }
                for h in self.hypotheses
            ],
        }


class InvestigationEngine:
    """Main investigation engine that coordinates multi-modal evidence collection
    and hypothesis generation."""

    def __init__(self, evidence_collector=None):
        self.evidence_collector = evidence_collector
        self.timelines: Dict[str, InvestigationTimeline] = {}

    def start_investigation(self, incident_id: str) -> InvestigationTimeline:
        """Start a new investigation for an incident."""
        timeline = InvestigationTimeline(incident_id=incident_id)
        self.timelines[incident_id] = timeline
        return timeline

    def get_timeline(self, incident_id: str) -> Optional[InvestigationTimeline]:
        """Get existing investigation timeline."""
        return self.timelines.get(incident_id)

    def collect_evidence(
        self,
        incident_id: str,
        evidence_types: Optional[List[EvidenceType]] = None,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        """Collect evidence from multiple sources for an incident."""
        timeline = self.timelines.get(incident_id)
        if not timeline:
            timeline = self.start_investigation(incident_id)

        if evidence_types is None:
            evidence_types = list(EvidenceType)

        collected = []
        for ev_type in evidence_types:
            if self.evidence_collector:
                items = self.evidence_collector.collect(
                    evidence_type=ev_type,
                    incident_id=incident_id,
                    time_range_minutes=time_range_minutes,
                )
            else:
                items = self._mock_collect(ev_type, incident_id, time_range_minutes)

            for item in items:
                timeline.add_evidence(item)
                collected.append(item)

        return collected

    def _mock_collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int,
    ) -> List[EvidenceItem]:
        """Mock evidence collection for testing."""
        items = []

        if evidence_type == EvidenceType.APPLICATION_LOGS:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.APPLICATION_LOGS,
                source="kubernetes",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "ERROR: Connection pool exhausted at 2026-12-01T10:15:23Z",
                    "WARN: Retry attempts exceeded for downstream service 'payment-api'",
                    "INFO: Circuit breaker opened for 'payment-api' at 10:15:25Z",
                ],
                verified=True,
                tags=["database", "connection_pool", "circuit_breaker"],
            ))

        elif evidence_type == EvidenceType.SYSTEM_METRICS:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.SYSTEM_METRICS,
                source="prometheus",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "CPU usage spiked from 45% to 98% at 10:14:00Z",
                    "Memory usage grew from 2.1GB to 7.8GB over 15 minutes",
                    "Request latency p99 increased from 120ms to 4.2s",
                ],
                verified=True,
                tags=["cpu", "memory", "latency"],
            ))

        elif evidence_type == EvidenceType.DISTRIBUTED_TRACES:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.DISTRIBUTED_TRACES,
                source="jaeger",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "Trace shows 3.8s spent in 'payment-api' DB query (normal: 45ms)",
                    "Upstream service 'checkout-service' timeout after 5s",
                    "No traces for 'payment-api' after 10:15:30Z (service unavailable)",
                ],
                verified=True,
                tags=["trace", "payment-api", "timeout"],
            ))

        elif evidence_type == EvidenceType.CONFIGURATION_FILES:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.CONFIGURATION_FILES,
                source="gitops",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "ConfigMap 'payment-api-config' updated at 10:10:00Z",
                    "Changed 'db.pool.max_connections' from 20 to 100",
                    "Changed 'db.query.timeout' from 5s to 30s",
                ],
                verified=True,
                tags=["config_change", "database", "pool_size"],
            ))

        elif evidence_type == EvidenceType.DEPLOYMENT_METADATA:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.DEPLOYMENT_METADATA,
                source="argocd",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "Deployment 'payment-api-v2.3.1' rolled out at 10:05:00Z",
                    "Canary analysis showed 2% error rate (threshold: 1%)",
                    "Promotion to full rollout proceeded despite canary failure",
                ],
                verified=True,
                tags=["deployment", "canary", "argocd"],
            ))

        elif evidence_type == EvidenceType.ERROR_SCREENSHOTS:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.ERROR_SCREENSHOTS,
                source="sentry",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "Screenshot shows 'Connection refused' error in payment flow",
                    "Stack trace points to 'pool.get_connection()' timeout",
                    "Error rate: 247 errors/minute at peak",
                ],
                verified=True,
                tags=["screenshot", "payment", "connection_error"],
            ))

        elif evidence_type == EvidenceType.MODEL_EVALUATION_REPORTS:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.MODEL_EVALUATION_REPORTS,
                source="mlflow",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "Model v2.3.1 drift score: PSI=0.42 (threshold: 0.25)",
                    "Feature 'user_lifetime_value' distribution shifted significantly",
                    "Accuracy dropped from 0.91 to 0.73 on validation set",
                ],
                verified=True,
                tags=["model_drift", "psi", "accuracy"],
            ))

        elif evidence_type == EvidenceType.PIPELINE_EXECUTION_RESULTS:
            items.append(EvidenceItem(
                evidence_type=EvidenceType.PIPELINE_EXECUTION_RESULTS,
                source="airflow",
                timestamp=datetime.utcnow(),
                parsed_observations=[
                    "Feature pipeline 'user_features_daily' failed at 09:45:00Z",
                    "Task 'compute_user_lifetime_value' returned null for 40% of users",
                    "Downstream model training used stale features from 09:30:00Z",
                ],
                verified=True,
                tags=["pipeline_failure", "feature_engineering", "stale_data"],
            ))

        return items

    def generate_hypotheses(self, incident_id: str) -> List[RootCauseHypothesis]:
        """Generate root-cause hypotheses based on collected evidence."""
        timeline = self.timelines.get(incident_id)
        if not timeline or not timeline.evidence_items:
            return []

        hypotheses = []

        # Hypothesis 1: Database connection pool exhaustion
        if self._has_evidence_tags(timeline, ["connection_pool", "database", "pool_size"]):
            hyp = RootCauseHypothesis(
                title="Database Connection Pool Exhaustion",
                description=(
                    "Application exhausted database connection pool due to increased "
                    "pool size configuration without corresponding database capacity increase. "
                    "Config change increased max_connections from 20 to 100, but database "
                    "max_connections limit remained at 100, causing contention."
                ),
                confidence=0.85,
                supporting_evidence_ids=[
                    e.id for e in timeline.evidence_items
                    if any(tag in e.tags for tag in ["connection_pool", "database", "pool_size"])
                ],
                category="config_drift",
            )
            hypotheses.append(hyp)

        # Hypothesis 2: Bad deployment with canary failure ignored
        if self._has_evidence_tags(timeline, ["deployment", "canary", "argocd"]):
            hyp = RootCauseHypothesis(
                title="Failed Canary Deployment Promoted to Production",
                description=(
                    "Deployment 'payment-api-v2.3.1' was promoted to full rollout despite "
                    "canary analysis showing 2% error rate (above 1% threshold). The new version "
                    "introduced a regression in database connection handling."
                ),
                confidence=0.90,
                supporting_evidence_ids=[
                    e.id for e in timeline.evidence_items
                    if any(tag in e.tags for tag in ["deployment", "canary", "argocd"])
                ],
                category="code_regression",
            )
            hypotheses.append(hyp)

        # Hypothesis 3: Model drift causing downstream failures
        if self._has_evidence_tags(timeline, ["model_drift", "psi", "accuracy"]):
            hyp = RootCauseHypothesis(
                title="ML Model Drift Causing Incorrect Predictions",
                description=(
                    "Model v2.3.1 shows significant feature drift (PSI=0.42) and accuracy "
                    "degradation (0.91 -> 0.73). Incorrect predictions may be causing "
                    "downstream payment validation failures."
                ),
                confidence=0.70,
                supporting_evidence_ids=[
                    e.id for e in timeline.evidence_items
                    if any(tag in e.tags for tag in ["model_drift", "psi", "accuracy"])
                ],
                category="model_degradation",
            )
            hypotheses.append(hyp)

        # Hypothesis 4: Pipeline failure causing stale features
        if self._has_evidence_tags(timeline, ["pipeline_failure", "feature_engineering", "stale_data"]):
            hyp = RootCauseHypothesis(
                title="Feature Pipeline Failure Causing Stale Model Inputs",
                description=(
                    "Daily feature pipeline failed to compute 'user_lifetime_value' for 40% "
                    "of users. Model trained on stale features from previous run, causing "
                    "degraded predictions and downstream errors."
                ),
                confidence=0.75,
                supporting_evidence_ids=[
                    e.id for e in timeline.evidence_items
                    if any(tag in e.tags for tag in ["pipeline_failure", "feature_engineering", "stale_data"])
                ],
                category="dependency_failure",
            )
            hypotheses.append(hyp)

        # Hypothesis 5: Resource exhaustion (memory leak)
        if self._has_evidence_tags(timeline, ["cpu", "memory", "latency"]):
            hyp = RootCauseHypothesis(
                title="Memory Leak Causing Resource Exhaustion",
                description=(
                    "Memory usage grew from 2.1GB to 7.8GB over 15 minutes, indicating "
                    "a memory leak in the payment-api service. This caused OOM kills and "
                    "connection pool exhaustion."
                ),
                confidence=0.65,
                supporting_evidence_ids=[
                    e.id for e in timeline.evidence_items
                    if any(tag in e.tags for tag in ["cpu", "memory", "latency"])
                ],
                category="resource_exhaustion",
            )
            hypotheses.append(hyp)

        # Add hypotheses to timeline
        for hyp in hypotheses:
            timeline.add_hypothesis(hyp)

        return hypotheses

    def _has_evidence_tags(self, timeline: InvestigationTimeline, tags: List[str]) -> bool:
        """Check if timeline has evidence with any of the given tags."""
        for evidence in timeline.evidence_items:
            if any(tag in evidence.tags for tag in tags):
                return True
        return False

    def rank_hypotheses(self, incident_id: str) -> List[RootCauseHypothesis]:
        """Rank hypotheses by confidence and evidence support."""
        timeline = self.timelines.get(incident_id)
        if not timeline:
            return []

        ranked = sorted(timeline.hypotheses, key=lambda h: h.confidence, reverse=True)
        return ranked

    def finalize_investigation(self, incident_id: str, root_cause: str) -> InvestigationTimeline:
        """Mark investigation as complete with final root cause."""
        timeline = self.timelines.get(incident_id)
        if timeline:
            timeline.status = "COMPLETED"
            timeline.final_root_cause = root_cause
            timeline.updated_at = datetime.utcnow()
        return timeline

    def export_timeline(self, incident_id: str) -> Dict[str, Any]:
        """Export investigation timeline as dictionary."""
        timeline = self.timelines.get(incident_id)
        if not timeline:
            return {}
        return timeline.to_dict()