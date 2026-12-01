"""Evidence Collectors for Multi-modal Investigation.

Each collector retrieves evidence from a specific source system.
In production, these would connect to actual systems (Kubernetes, Prometheus, Jaeger, etc.).
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from abc import ABC, abstractmethod
import uuid

from .engine import EvidenceItem, EvidenceType


class EvidenceCollector(ABC):
    """Base class for evidence collectors."""

    @abstractmethod
    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        """Collect evidence of a specific type."""
        pass


class LogCollector(EvidenceCollector):
    """Collects application logs from logging systems."""

    def __init__(self, log_sources: Optional[Dict[str, Any]] = None):
        self.log_sources = log_sources or {
            "kubernetes": {"enabled": True},
            "elastic": {"enabled": False},
            "splunk": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.APPLICATION_LOGS:
            return []

        items = []
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(minutes=time_range_minutes)

        # In production, query actual log sources
        # For now, return structured mock data
        items.append(EvidenceItem(
            id=f"ev-log-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.APPLICATION_LOGS,
            source="kubernetes",
            timestamp=end_time,
            raw_data={
                "query": f"timestamp:[{start_time.isoformat()} TO {end_time.isoformat()}]",
                "namespace": "production",
            },
            parsed_observations=[
                "ERROR 2026-12-01T10:15:23.456Z payment-api Connection pool exhausted (100/100)",
                "WARN  2026-12-01T10:15:24.123Z payment-api Retry 3/3 failed for payment-gateway",
                "INFO  2026-12-01T10:15:25.789Z payment-api Circuit breaker OPEN for payment-gateway",
                "ERROR 2026-12-01T10:15:26.001Z checkout-service Downstream timeout: payment-api",
            ],
            verified=True,
            tags=["error", "connection_pool", "circuit_breaker", "timeout"],
        ))

        return items


class MetricsCollector(EvidenceCollector):
    """Collects system metrics from monitoring systems."""

    def __init__(self, metrics_sources: Optional[Dict[str, Any]] = None):
        self.metrics_sources = metrics_sources or {
            "prometheus": {"enabled": True},
            "datadog": {"enabled": False},
            "cloudwatch": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.SYSTEM_METRICS:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-metric-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.SYSTEM_METRICS,
            source="prometheus",
            timestamp=end_time,
            raw_data={
                "queries": [
                    "container_cpu_usage_seconds_total{pod=~'payment-api-.*'}",
                    "container_memory_usage_bytes{pod=~'payment-api-.*'}",
                    "http_request_duration_seconds{pod=~'payment-api-.*',quantile='0.99'}",
                ],
                "time_range": f"[{time_range_minutes}m]",
            },
            parsed_observations=[
                "CPU usage: spike from 45% to 98% at 10:14:00Z (300% increase)",
                "Memory usage: steady growth from 2.1GB to 7.8GB over 15 minutes (271% increase)",
                "Request latency p99: increased from 120ms to 4.2s (35x degradation)",
                "Request rate: dropped from 1,200 req/s to 45 req/s (96% decrease)",
                "Error rate: increased from 0.1% to 23% at peak",
            ],
            verified=True,
            tags=["cpu", "memory", "latency", "throughput", "error_rate"],
        ))

        return items


class TracesCollector(EvidenceCollector):
    """Collects distributed traces from tracing systems."""

    def __init__(self, trace_sources: Optional[Dict[str, Any]] = None):
        self.trace_sources = trace_sources or {
            "jaeger": {"enabled": True},
            "zipkin": {"enabled": False},
            "tempo": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.DISTRIBUTED_TRACES:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-trace-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.DISTRIBUTED_TRACES,
            source="jaeger",
            timestamp=end_time,
            raw_data={
                "service": "payment-api",
                "operation": "ProcessPayment",
                "time_range": f"[{time_range_minutes}m]",
                "min_duration_ms": 1000,
            },
            parsed_observations=[
                "Trace a1b2c3d4: 3.8s total, 3.75s in DB query 'SELECT * FROM transactions' (normal: 45ms)",
                "Trace e5f6g7h8: checkout-service -> payment-api timeout after 5s (retries: 3)",
                "Trace i9j0k1l2: payment-api returned 503 after 10:15:30Z (no healthy endpoints)",
                "Service map shows: checkout-service -> payment-api -> postgresql (all degraded)",
                "Critical path: 94% of latency in database layer",
            ],
            verified=True,
            tags=["trace", "payment-api", "database", "timeout", "503"],
        ))

        return items


class ConfigCollector(EvidenceCollector):
    """Collects configuration files and changes from GitOps/config systems."""

    def __init__(self, config_sources: Optional[Dict[str, Any]] = None):
        self.config_sources = config_sources or {
            "gitops": {"enabled": True, "repo": "infra-config"},
            "consul": {"enabled": False},
            "etcd": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.CONFIGURATION_FILES:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-config-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.CONFIGURATION_FILES,
            source="gitops",
            timestamp=end_time,
            raw_data={
                "repository": "infra-config",
                "path": "services/payment-api/config.yaml",
                "commits_analyzed": 5,
            },
            parsed_observations=[
                "Commit abc1234 (2026-12-01T10:10:00Z): Updated payment-api ConfigMap",
                "  - db.pool.max_connections: 20 -> 100 (400% increase)",
                "  - db.pool.min_idle: 5 -> 20",
                "  - db.query.timeout: 5s -> 30s (500% increase)",
                "  - circuit_breaker.threshold: 5 -> 50 (900% increase)",
                "No corresponding database capacity increase in infra-config/db/postgresql.yaml",
                "PR #2847 approved by platform-team, merged without DBA review",
            ],
            verified=True,
            tags=["config_change", "database", "pool_size", "circuit_breaker", "unreviewed"],
        ))

        return items


class DeploymentCollector(EvidenceCollector):
    """Collects deployment metadata from CI/CD systems."""

    def __init__(self, deployment_sources: Optional[Dict[str, Any]] = None):
        self.deployment_sources = deployment_sources or {
            "argocd": {"enabled": True},
            "spinnaker": {"enabled": False},
            "flux": {"enabled": False},
            "github_actions": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.DEPLOYMENT_METADATA:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-deploy-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.DEPLOYMENT_METADATA,
            source="argocd",
            timestamp=end_time,
            raw_data={
                "application": "payment-api",
                "namespace": "production",
                "sync_window": f"[{time_range_minutes}m]",
            },
            parsed_observations=[
                "Deployment 'payment-api-v2.3.1' initiated at 10:05:00Z via ArgoCD",
                "Canary analysis (10:05:00 - 10:10:00): 2.1% error rate (threshold: 1.0%)",
                "Canary analysis: p99 latency 850ms (threshold: 200ms)",
                "Automated promotion to 100% proceeded at 10:10:30Z despite canary failure",
                "Rollback initiated at 10:16:00Z after alert fired",
                "Previous version v2.3.0 had 0.05% error rate and 45ms p99",
            ],
            verified=True,
            tags=["deployment", "canary", "argocd", "failed_canary", "auto_promotion"],
        ))

        return items


class ScreenshotCollector(EvidenceCollector):
    """Collects error screenshots from error tracking systems."""

    def __init__(self, screenshot_sources: Optional[Dict[str, Any]] = None):
        self.screenshot_sources = screenshot_sources or {
            "sentry": {"enabled": True},
            "datadog": {"enabled": False},
            "rollbar": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.ERROR_SCREENSHOTS:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-screenshot-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.ERROR_SCREENSHOTS,
            source="sentry",
            timestamp=end_time,
            raw_data={
                "project": "payment-api",
                "event_count": 1247,
                "time_range": f"[{time_range_minutes}m]",
            },
            parsed_observations=[
                "Screenshot: 'Connection refused' error modal in payment checkout flow",
                "Stack trace: pool.get_connection() -> asyncio.TimeoutError at line 234",
                "Error context: user_id=12345, cart_value=$299.99, payment_method=credit_card",
                "Error rate: 247 errors/minute at peak (10:15-10:16)",
                "Affected users: 1,247 unique users in 15-minute window",
                "Browser distribution: Chrome 68%, Firefox 22%, Safari 10%",
            ],
            verified=True,
            tags=["screenshot", "payment", "connection_error", "user_impact", "stack_trace"],
        ))

        return items


class ModelReportCollector(EvidenceCollector):
    """Collects model evaluation reports from ML platforms."""

    def __init__(self, model_sources: Optional[Dict[str, Any]] = None):
        self.model_sources = model_sources or {
            "mlflow": {"enabled": True},
            "wandb": {"enabled": False},
            "clearml": {"enabled": False},
            "vertex_ai": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.MODEL_EVALUATION_REPORTS:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-model-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.MODEL_EVALUATION_REPORTS,
            source="mlflow",
            timestamp=end_time,
            raw_data={
                "model_name": "payment-fraud-detector",
                "version": "v2.3.1",
                "experiment": "fraud-detection-production",
            },
            parsed_observations=[
                "Model v2.3.1 deployed at 10:05:00Z (same time as payment-api deployment)",
                "PSI (Population Stability Index): 0.42 (alert threshold: 0.25, critical: 0.5)",
                "Feature 'user_lifetime_value': KS-test p-value = 1.2e-10 (significant drift)",
                "Feature 'transaction_frequency_7d': PSI = 0.38 (drift detected)",
                "Accuracy on validation set: 0.73 (baseline v2.3.0: 0.91, 20% drop)",
                "Precision@1: 0.68 (baseline: 0.89), Recall@1: 0.71 (baseline: 0.87)",
                "False positive rate increased from 2.1% to 18.7%",
                "Training data freshness: last retrain 14 days ago (policy: 7 days)",
            ],
            verified=True,
            tags=["model_drift", "psi", "accuracy", "fraud_detection", "stale_training"],
        ))

        return items


class PipelineCollector(EvidenceCollector):
    """Collects pipeline execution results from orchestration systems."""

    def __init__(self, pipeline_sources: Optional[Dict[str, Any]] = None):
        self.pipeline_sources = pipeline_sources or {
            "airflow": {"enabled": True},
            "dagster": {"enabled": False},
            "prefect": {"enabled": False},
            "tekton": {"enabled": False},
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        if evidence_type != EvidenceType.PIPELINE_EXECUTION_RESULTS:
            return []

        items = []
        end_time = datetime.utcnow()

        items.append(EvidenceItem(
            id=f"ev-pipeline-{uuid.uuid4().hex[:8]}",
            evidence_type=EvidenceType.PIPELINE_EXECUTION_RESULTS,
            source="airflow",
            timestamp=end_time,
            raw_data={
                "dag_id": "user_features_daily",
                "run_id": "scheduled__2026-12-01T09:00:00+00:00",
                "tasks_analyzed": 12,
            },
            parsed_observations=[
                "DAG 'user_features_daily' failed at 09:45:00Z (task: compute_user_lifetime_value)",
                "Task 'compute_user_lifetime_value' returned NULL for 4,847/12,000 users (40.4%)",
                "Root cause: Source table 'raw_transactions' missing data for 2026-11-30",
                "Upstream dependency 'ingest_transactions' completed with warnings (partial data)",
                "Downstream model training 'fraud_model_retrain' used features from 09:30 run",
                "Feature staleness: 15 hours at time of incident (policy: < 4 hours)",
                "Alert 'feature_freshness_sla_breach' fired at 10:00:00Z but not acted upon",
            ],
            verified=True,
            tags=["pipeline_failure", "feature_engineering", "stale_data", "upstream_dependency", "sla_breach"],
        ))

        return items


class UnifiedEvidenceCollector:
    """Unified collector that coordinates all evidence collectors."""

    def __init__(self):
        self.collectors = {
            EvidenceType.APPLICATION_LOGS: LogCollector(),
            EvidenceType.SYSTEM_METRICS: MetricsCollector(),
            EvidenceType.DISTRIBUTED_TRACES: TracesCollector(),
            EvidenceType.CONFIGURATION_FILES: ConfigCollector(),
            EvidenceType.DEPLOYMENT_METADATA: DeploymentCollector(),
            EvidenceType.ERROR_SCREENSHOTS: ScreenshotCollector(),
            EvidenceType.MODEL_EVALUATION_REPORTS: ModelReportCollector(),
            EvidenceType.PIPELINE_EXECUTION_RESULTS: PipelineCollector(),
        }

    def collect(
        self,
        evidence_type: EvidenceType,
        incident_id: str,
        time_range_minutes: int = 60,
    ) -> List[EvidenceItem]:
        """Collect evidence from a specific collector."""
        collector = self.collectors.get(evidence_type)
        if collector:
            return collector.collect(evidence_type, incident_id, time_range_minutes)
        return []

    def collect_all(
        self,
        incident_id: str,
        evidence_types: Optional[List[EvidenceType]] = None,
        time_range_minutes: int = 60,
    ) -> Dict[EvidenceType, List[EvidenceItem]]:
        """Collect evidence from all specified collectors."""
        if evidence_types is None:
            evidence_types = list(EvidenceType)

        results = {}
        for ev_type in evidence_types:
            results[ev_type] = self.collect(ev_type, incident_id, time_range_minutes)
        return results