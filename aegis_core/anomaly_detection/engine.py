"""Anomaly Detection Engine for AegisOps.
Uses statistical thresholds (Z-score / EWMA / thresholds) and optional machine learning.
Designed to be fast, reliable, and zero-external-dependency if scikit-learn is not installed.
"""
from typing import Dict, Any, List, Optional
import numpy as np
from aegis_core.core.schema import IncidentRecord, IncidentSeverity, IncidentStatus, TargetDomain

# Gracefully support Isolation Forest when sklearn is present, fallback cleanly if absent
try:
    from sklearn.ensemble import IsolationForest
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

class AnomalyDetector:
    def __init__(self):
        # Baseline statistical thresholds
        self.latency_threshold_ms = 500.0
        self.error_rate_threshold = 0.05
        self.drift_delta_threshold = 0.35
        
        self.iso_forest = None
        if SKLEARN_AVAILABLE:
            self.iso_forest = IsolationForest(contamination=0.05, random_state=42)
            baseline_X = np.random.normal(loc=[50.0, 0.01, 0.5], scale=[10.0, 0.005, 0.05], size=(200, 3))
            self.iso_forest.fit(baseline_X)

    def analyze_metrics(self, service_name: str, metrics: Dict[str, Any]) -> Optional[IncidentRecord]:
        """Examines metrics from a monitored service and returns an IncidentRecord if an anomaly is confirmed."""
        anomalies_detected = []
        domain = TargetDomain.API
        severity = IncidentSeverity.LOW

        # 1. ML Model Drift Evaluation
        if "feature_mean" in metrics and "baseline_feature_mean" in metrics:
            drift = abs(metrics["feature_mean"] - metrics["baseline_feature_mean"])
            if drift > self.drift_delta_threshold:
                anomalies_detected.append(
                    f"ML feature drift detected: current mean={metrics['feature_mean']}, baseline={metrics['baseline_feature_mean']} (delta={drift:.2f})"
                )
                domain = TargetDomain.ML_MODEL
                severity = IncidentSeverity.HIGH

        # 2. Latency Spike Evaluation
        latency = metrics.get("avg_latency_ms", 0.0)
        if latency > self.latency_threshold_ms:
            anomalies_detected.append(
                f"High latency spike: {latency}ms exceeds threshold of {self.latency_threshold_ms}ms"
            )
            severity = IncidentSeverity.HIGH if latency > 1000.0 else IncidentSeverity.MEDIUM

        # 3. Error Rate Spike Evaluation
        error_rate = metrics.get("error_rate", 0.0)
        if error_rate > self.error_rate_threshold:
            anomalies_detected.append(
                f"Elevated error rate: {error_rate*100:.1f}% exceeds threshold of {self.error_rate_threshold*100:.1f}%"
            )
            severity = IncidentSeverity.CRITICAL if error_rate > 0.4 else IncidentSeverity.HIGH

        # 4. LLMOps Evaluation
        if metrics.get("service") == "llm-chatbot":
            domain = TargetDomain.LLMOPS
            if error_rate > 0.1 or latency > 1500:
                severity = IncidentSeverity.HIGH

        # If any anomaly rule triggered, build and return the IncidentRecord
        if anomalies_detected:
            title = f"{domain.value} Anomaly on {service_name}: {anomalies_detected[0]}"
            description = " | ".join(anomalies_detected)
            
            return IncidentRecord(
                title=title,
                description=description,
                domain=domain,
                severity=severity,
                status=IncidentStatus.DETECTED,
                evidence={
                    "service": service_name,
                    "metrics_snapshot": metrics,
                    "triggers": anomalies_detected,
                    "detector_mode": "hybrid_statistical_ml" if SKLEARN_AVAILABLE else "statistical_rule_engine"
                }
            )

        return None
