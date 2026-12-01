"""Predictive Incident Prevention Engine.
Uses historical metrics and time-series analysis to identify patterns leading to incidents,
enabling proactive remediation before incidents occur.
"""
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from collections import defaultdict, deque
import math
import statistics
import numpy as np


class PredictionType(Enum):
    DRIFT = "drift"
    RESOURCE_EXHAUSTION = "resource_exhaustion"
    LATENCY_DEGRADATION = "latency_degradation"
    ERROR_RATE_SPIKE = "error_rate_spike"
    CASCADING_FAILURE = "cascading_failure"
    CAPACITY_SATURATION = "capacity_saturation"


class PredictionConfidence(Enum):
    LOW = "low"           # < 50%
    MEDIUM = "medium"     # 50-75%
    HIGH = "high"         # 75-90%
    VERY_HIGH = "very_high"  # > 90%


@dataclass
class MetricSample:
    """A single metric data point."""
    timestamp: datetime
    values: Dict[str, float]


@dataclass
class IncidentPattern:
    """A learned pattern that precedes incidents."""
    pattern_id: str
    pattern_type: PredictionType
    description: str
    precursor_metrics: Dict[str, Any]  # Metric thresholds and trends
    time_window_minutes: int           # How long before incident the pattern appears
    historical_occurrences: int
    true_positive_rate: float
    false_positive_rate: float
    last_seen: datetime
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Prediction:
    """A prediction of potential future incident."""
    prediction_id: str
    service_id: str
    prediction_type: PredictionType
    confidence: PredictionConfidence
    confidence_score: float  # 0-1
    predicted_time: datetime  # When incident likely to occur
    time_horizon_minutes: int  # Minutes until predicted incident
    precursor_evidence: Dict[str, Any]
    recommended_actions: List[str]
    risk_score: float  # 0-100
    pattern_matched: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


class TimeSeriesAnalyzer:
    """Analyzes time-series metrics for trend detection and anomaly prediction."""

    def __init__(self, window_size: int = 60):
        self.window_size = window_size  # Number of samples to keep

    def detect_trend(self, values: List[float], min_samples: int = 10) -> Tuple[str, float]:
        """Detect trend direction and strength.
        Returns: (trend_direction, strength) where direction is 'increasing', 'decreasing', 'stable'
        """
        if len(values) < min_samples:
            return "insufficient_data", 0.0

        # Use linear regression slope
        x = np.arange(len(values))
        y = np.array(values)

        # Simple linear regression
        n = len(values)
        x_mean = np.mean(x)
        y_mean = np.mean(y)

        numerator = np.sum((x - x_mean) * (y - y_mean))
        denominator = np.sum((x - x_mean) ** 2)

        if denominator == 0:
            return "stable", 0.0

        slope = numerator / denominator

        # Normalize slope by mean value for relative strength
        strength = abs(slope) / (abs(y_mean) + 1e-6) * 100

        if slope > 0.01:
            return "increasing", min(1.0, strength)
        elif slope < -0.01:
            return "decreasing", min(1.0, strength)
        else:
            return "stable", min(1.0, strength)

    def detect_seasonality(self, values: List[float], period: int = 60) -> float:
        """Detect seasonal patterns. Returns strength 0-1."""
        if len(values) < period * 2:
            return 0.0

        # Simple autocorrelation at period lag
        n = len(values)
        mean = np.mean(values)
        var = np.var(values)
        if var == 0:
            return 0.0

        autocorr = 0.0
        count = 0
        for i in range(n - period):
            autocorr += (values[i] - mean) * (values[i + period] - mean)
            count += 1

        if count == 0:
            return 0.0

        autocorr = autocorr / count / var
        return max(0.0, autocorr)

    def predict_next_values(self, values: List[float], horizon: int = 5) -> List[float]:
        """Simple exponential smoothing prediction."""
        if len(values) < 3:
            return [values[-1]] * horizon if values else [0.0] * horizon

        # Simple exponential smoothing
        alpha = 0.3
        level = values[0]
        trend = values[1] - values[0] if len(values) > 1 else 0

        for v in values[1:]:
            new_level = alpha * v + (1 - alpha) * (level + trend)
            trend = alpha * (new_level - level) + (1 - alpha) * trend
            level = new_level

        predictions = []
        for h in range(1, horizon + 1):
            predictions.append(level + h * trend)

        return predictions

    def calculate_anomaly_score(self, values: List[float], window: int = 20) -> float:
        """Calculate anomaly score based on statistical deviation."""
        if len(values) < window:
            return 0.0

        recent = values[-window:]
        mean = np.mean(recent)
        std = np.std(recent)

        if std == 0:
            return 0.0

        # Z-score of latest value
        z_score = abs(values[-1] - mean) / std
        # Normalize to 0-1 (z-score of 3 = 0.95 probability)
        return min(1.0, z_score / 3.0)


class IncidentPredictor:
    """Predictive Incident Prevention Engine.

    Features:
    - Learns patterns from historical incidents and metrics
    - Detects precursor patterns in real-time metrics
    - Predicts incidents before they occur with time horizons
    - Recommends preventive actions based on prediction type
    - Continuous learning from prediction outcomes
    """

    def __init__(self, memory_store=None):
        self.analyzer = TimeSeriesAnalyzer()
        self.memory_store = memory_store
        self.metric_buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1440))  # 24h at 1min
        self.learned_patterns: Dict[str, IncidentPattern] = {}
        self.active_predictions: Dict[str, Prediction] = {}
        self.prediction_history: List[Prediction] = []
        self.service_metrics: Dict[str, Dict[str, List[float]]] = defaultdict(
            lambda: defaultdict(list)
        )

        # Initialize with known patterns
        self._initialize_known_patterns()

    def _initialize_known_patterns(self):
        """Initialize with known incident precursor patterns."""
        patterns = [
            IncidentPattern(
                pattern_id="pattern_ml_drift",
                pattern_type=PredictionType.DRIFT,
                description="ML model feature/concept drift detected via input distribution shift",
                precursor_metrics={
                    "feature_drift": {"threshold": 0.15, "trend": "increasing"},
                    "prediction_confidence": {"threshold": 0.7, "trend": "decreasing"},
                    "latency_p99": {"threshold": 200, "trend": "increasing"}
                },
                time_window_minutes=30,
                historical_occurrences=15,
                true_positive_rate=0.87,
                false_positive_rate=0.12,
                last_seen=datetime.utcnow()
            ),
            IncidentPattern(
                pattern_id="pattern_memory_leak",
                pattern_type=PredictionType.RESOURCE_EXHAUSTION,
                description="Memory leak leading to OOM kills",
                precursor_metrics={
                    "memory_usage_mb": {"threshold": 1000, "trend": "increasing"},
                    "gc_frequency": {"threshold": 10, "trend": "increasing"},
                    "cpu_utilization": {"threshold": 80, "trend": "stable"}
                },
                time_window_minutes=60,
                historical_occurrences=8,
                true_positive_rate=0.92,
                false_positive_rate=0.08,
                last_seen=datetime.utcnow()
            ),
            IncidentPattern(
                pattern_id="pattern_latency_degradation",
                pattern_type=PredictionType.LATENCY_DEGRADATION,
                description="Gradual latency increase due to resource contention",
                precursor_metrics={
                    "latency_p50": {"threshold": 100, "trend": "increasing"},
                    "latency_p99": {"threshold": 500, "trend": "increasing"},
                    "queue_depth": {"threshold": 50, "trend": "increasing"},
                    "cpu_utilization": {"threshold": 70, "trend": "increasing"}
                },
                time_window_minutes=20,
                historical_occurrences=22,
                true_positive_rate=0.81,
                false_positive_rate=0.15,
                last_seen=datetime.utcnow()
            ),
            IncidentPattern(
                pattern_id="pattern_error_rate_spike",
                pattern_type=PredictionType.ERROR_RATE_SPIKE,
                description="Cascading errors from downstream dependency failure",
                precursor_metrics={
                    "error_rate": {"threshold": 0.05, "trend": "increasing"},
                    "timeout_rate": {"threshold": 0.1, "trend": "increasing"},
                    "downstream_latency": {"threshold": 5000, "trend": "increasing"}
                },
                time_window_minutes=10,
                historical_occurrences=18,
                true_positive_rate=0.89,
                false_positive_rate=0.11,
                last_seen=datetime.utcnow()
            ),
            IncidentPattern(
                pattern_id="pattern_cascading_failure",
                pattern_type=PredictionType.CASCADING_FAILURE,
                description="Dependency chain failure propagating upstream",
                precursor_metrics={
                    "dependency_error_rate": {"threshold": 0.1, "trend": "increasing"},
                    "circuit_breaker_open": {"threshold": 1, "trend": "increasing"},
                    "retry_rate": {"threshold": 0.3, "trend": "increasing"},
                    "thread_pool_usage": {"threshold": 0.8, "trend": "increasing"}
                },
                time_window_minutes=15,
                historical_occurrences=12,
                true_positive_rate=0.85,
                false_positive_rate=0.10,
                last_seen=datetime.utcnow()
            ),
            IncidentPattern(
                pattern_id="pattern_capacity_saturation",
                pattern_type=PredictionType.CAPACITY_SATURATION,
                description="Service approaching capacity limits",
                precursor_metrics={
                    "cpu_utilization": {"threshold": 85, "trend": "increasing"},
                    "memory_utilization": {"threshold": 90, "trend": "increasing"},
                    "disk_usage": {"threshold": 85, "trend": "increasing"},
                    "request_queue_length": {"threshold": 100, "trend": "increasing"}
                },
                time_window_minutes=45,
                historical_occurrences=10,
                true_positive_rate=0.83,
                false_positive_rate=0.14,
                last_seen=datetime.utcnow()
            )
        ]

        for p in patterns:
            self.learned_patterns[p.pattern_id] = p

    def ingest_metrics(self, service_id: str, metrics: Dict[str, float], timestamp: Optional[datetime] = None):
        """Ingest metrics for a service and update predictions."""
        ts = timestamp or datetime.utcnow()

        # Store in buffer
        sample = MetricSample(timestamp=ts, values=metrics)
        self.metric_buffers[service_id].append(sample)

        # Update time-series for each metric
        for metric_name, value in metrics.items():
            self.service_metrics[service_id][metric_name].append(value)
            # Keep last 1440 samples (24 hours at 1 minute)
            if len(self.service_metrics[service_id][metric_name]) > 1440:
                self.service_metrics[service_id][metric_name].pop(0)

        # Run prediction analysis
        self._analyze_and_predict(service_id)

    def _analyze_and_predict(self, service_id: str):
        """Analyze metrics and generate predictions for a service."""
        metrics = self.service_metrics.get(service_id, {})
        if not metrics:
            return

        # Check each learned pattern
        for pattern_id, pattern in self.learned_patterns.items():
            prediction = self._match_pattern(service_id, pattern, metrics)
            if prediction:
                self.active_predictions[prediction.prediction_id] = prediction
                self.prediction_history.append(prediction)

        # Clean old predictions (older than 2 hours)
        cutoff = datetime.utcnow() - timedelta(hours=2)
        self.active_predictions = {
            k: v for k, v in self.active_predictions.items()
            if v.created_at > cutoff
        }

    def _match_pattern(
        self, service_id: str, pattern: IncidentPattern, metrics: Dict[str, List[float]]
    ) -> Optional[Prediction]:
        """Check if current metrics match a known incident pattern."""
        matches = 0
        total_conditions = len(pattern.precursor_metrics)
        evidence = {}

        for metric_name, condition in pattern.precursor_metrics.items():
            values = metrics.get(metric_name, [])
            if len(values) < 10:
                continue

            threshold = condition.get("threshold", 0)
            expected_trend = condition.get("trend", "increasing")

            # Check threshold
            current_value = values[-1]
            threshold_met = current_value >= threshold if expected_trend == "increasing" else current_value <= threshold

            # Check trend
            trend, strength = self.analyzer.detect_trend(values[-30:])  # Last 30 minutes
            trend_matches = trend == expected_trend or (expected_trend == "increasing" and trend == "increasing") or (expected_trend == "decreasing" and trend == "decreasing")

            if threshold_met and trend_matches:
                matches += 1
                evidence[metric_name] = {
                    "current": current_value,
                    "threshold": threshold,
                    "trend": trend,
                    "trend_strength": strength,
                    "matched": True
                }
            else:
                evidence[metric_name] = {
                    "current": current_value,
                    "threshold": threshold,
                    "trend": trend,
                    "trend_strength": strength,
                    "matched": False
                }

        # Calculate match score
        match_ratio = matches / total_conditions if total_conditions > 0 else 0

        # Require at least 60% of conditions met
        if match_ratio < 0.6:
            return None

        # Calculate confidence based on pattern reliability and match strength
        confidence_score = match_ratio * pattern.true_positive_rate * (1 - pattern.false_positive_rate)

        # Determine confidence level
        if confidence_score >= 0.9:
            confidence = PredictionConfidence.VERY_HIGH
        elif confidence_score >= 0.75:
            confidence = PredictionConfidence.HIGH
        elif confidence_score >= 0.5:
            confidence = PredictionConfidence.MEDIUM
        else:
            confidence = PredictionConfidence.LOW

        # Predict time to incident based on pattern's time window
        # Adjust based on how quickly metrics are changing
        avg_trend_strength = np.mean([e.get("trend_strength", 0) for e in evidence.values() if e.get("matched")])
        time_factor = 1.0 + (1.0 - avg_trend_strength)  # Slower trend = more time
        predicted_minutes = int(pattern.time_window_minutes * time_factor)
        predicted_time = datetime.utcnow() + timedelta(minutes=predicted_minutes)

        # Calculate risk score
        risk_score = confidence_score * 100

        # Generate recommended actions
        recommended_actions = self._generate_preventive_actions(pattern.prediction_type, evidence)

        prediction = Prediction(
            prediction_id=f"pred_{service_id}_{pattern.pattern_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            service_id=service_id,
            prediction_type=pattern.prediction_type,
            confidence=confidence,
            confidence_score=confidence_score,
            predicted_time=predicted_time,
            time_horizon_minutes=predicted_minutes,
            precursor_evidence=evidence,
            recommended_actions=recommended_actions,
            risk_score=risk_score,
            pattern_matched=pattern.pattern_id
        )

        return prediction

    def _generate_preventive_actions(
        self, prediction_type: PredictionType, evidence: Dict[str, Any]
    ) -> List[str]:
        """Generate preventive actions based on prediction type."""
        actions = []

        if prediction_type == PredictionType.DRIFT:
            actions = [
                "Trigger automated model retraining pipeline",
                "Deploy validated fallback model version",
                "Enable feature store drift monitoring alerts",
                "Increase inference logging for root cause analysis",
                "Prepare canary deployment of retrained model"
            ]
        elif prediction_type == PredictionType.RESOURCE_EXHAUSTION:
            actions = [
                "Scale horizontally: add service replicas",
                "Increase container memory limits",
                "Enable memory profiling to identify leak",
                "Implement proactive restart before OOM",
                "Add circuit breakers to reduce load"
            ]
        elif prediction_type == PredictionType.LATENCY_DEGRADATION:
            actions = [
                "Scale out: add worker instances",
                "Enable request caching for hot paths",
                "Optimize database connection pool",
                "Implement async processing for non-critical ops",
                "Pre-warm standby instances"
            ]
        elif prediction_type == PredictionType.ERROR_RATE_SPIKE:
            actions = [
                "Enable aggressive circuit breakers for failing dependencies",
                "Increase timeout thresholds temporarily",
                "Add retry logic with exponential backoff",
                "Route traffic to healthy regions/azs",
                "Activate fallback responses"
            ]
        elif prediction_type == PredictionType.CASCADING_FAILURE:
            actions = [
                "Isolate failing dependency with circuit breaker",
                "Enable bulkhead pattern for resource isolation",
                "Reduce non-critical traffic load",
                "Activate degraded mode with reduced functionality",
                "Alert on-call for dependency investigation"
            ]
        elif prediction_type == PredictionType.CAPACITY_SATURATION:
            actions = [
                "Auto-scale: increase replica count",
                "Enable request queuing with backpressure",
                "Offload batch workloads to separate workers",
                "Implement request prioritization",
                "Provision additional infrastructure capacity"
            ]

        return actions[:3]  # Top 3 actions

    def get_active_predictions(self, service_id: Optional[str] = None) -> List[Prediction]:
        """Get currently active predictions."""
        predictions = list(self.active_predictions.values())

        if service_id:
            predictions = [p for p in predictions if p.service_id == service_id]

        # Sort by risk score (highest first) then by time horizon (soonest first)
        predictions.sort(key=lambda x: (-x.risk_score, x.time_horizon_minutes))

        return predictions

    def get_predictions_summary(self) -> Dict[str, Any]:
        """Get summary of all predictions."""
        predictions = list(self.active_predictions.values())

        by_type = defaultdict(int)
        by_confidence = defaultdict(int)
        by_service = defaultdict(int)

        for p in predictions:
            by_type[p.prediction_type.value] += 1
            by_confidence[p.confidence.value] += 1
            by_service[p.service_id] += 1

        return {
            "total_active_predictions": len(predictions),
            "by_type": dict(by_type),
            "by_confidence": dict(by_confidence),
            "by_service": dict(by_service),
            "high_risk_predictions": [
                {
                    "prediction_id": p.prediction_id,
                    "service_id": p.service_id,
                    "type": p.prediction_type.value,
                    "confidence": p.confidence.value,
                    "time_horizon_minutes": p.time_horizon_minutes,
                    "risk_score": round(p.risk_score, 1),
                    "top_action": p.recommended_actions[0] if p.recommended_actions else "None"
                }
                for p in sorted(predictions, key=lambda x: -x.risk_score)[:10]
            ]
        }

    def record_prediction_outcome(
        self, prediction_id: str, actual_outcome: str, incident_id: Optional[str] = None
    ):
        """Record the actual outcome of a prediction for learning."""
        prediction = self.active_predictions.get(prediction_id)
        if not prediction:
            # Check history
            for p in self.prediction_history:
                if p.prediction_id == prediction_id:
                    prediction = p
                    break

        if not prediction:
            return

        # Update pattern statistics
        pattern = self.learned_patterns.get(prediction.pattern_matched)
        if pattern:
            pattern.historical_occurrences += 1
            if actual_outcome == "incident_occurred":
                pattern.true_positive_rate = (
                    pattern.true_positive_rate * (pattern.historical_occurrences - 1) + 1
                ) / pattern.historical_occurrences
            elif actual_outcome == "false_alarm":
                pattern.false_positive_rate = (
                    pattern.false_positive_rate * (pattern.historical_occurrences - 1) + 1
                ) / pattern.historical_occurrences
            pattern.last_seen = datetime.utcnow()

        # Store in memory if available
        if self.memory_store:
            self.memory_store.record_incident({
                "id": f"prediction_outcome_{prediction_id}",
                "domain": "PREDICTION",
                "title": f"Prediction {prediction.prediction_type.value} - {actual_outcome}",
                "description": f"Predicted {prediction.prediction_type.value} for {prediction.service_id}. Outcome: {actual_outcome}",
                "root_cause": f"Pattern: {prediction.pattern_matched}",
                "action_executed": f"Prediction recorded with {actual_outcome}",
                "verification_passed": actual_outcome == "incident_occurred"
            })

    def learn_from_incident(self, incident: Dict[str, Any], preceding_metrics: List[Dict[str, Any]]):
        """Learn new patterns from resolved incidents."""
        # Extract metrics from the hour before the incident
        incident_time = incident.get("detected_at", datetime.utcnow())
        if isinstance(incident_time, str):
            incident_time = datetime.fromisoformat(incident_time)

        # Analyze precursor metrics
        precursor_window = [
            m for m in preceding_metrics
            if (incident_time - m.get("timestamp", incident_time)).total_seconds() < 3600
        ]

        if len(precursor_window) < 5:
            return

        # Try to identify new pattern
        # This is a simplified version - in production would use ML clustering
        metric_trends = {}
        for metric_name in ["latency_p99", "error_rate", "cpu_utilization", "memory_usage_mb", "feature_drift"]:
            values = [m.get(metric_name) for m in precursor_window if metric_name in m]
            if len(values) >= 5:
                trend, strength = self.analyzer.detect_trend(values)
                if strength > 0.3:  # Significant trend
                    metric_trends[metric_name] = {"trend": trend, "strength": strength}

        if len(metric_trends) >= 2:
            # Create or update pattern
            pattern_id = f"learned_{incident.get('domain', 'UNKNOWN')}_{incident.get('id', 'unknown')[:8]}"

            if pattern_id not in self.learned_patterns:
                # Determine prediction type from incident domain
                pred_type = self._infer_prediction_type(incident)

                precursor_metrics = {}
                for metric, info in metric_trends.items():
                    threshold = np.percentile(
                        [m.get(metric, 0) for m in precursor_window if metric in m],
                        75
                    )
                    precursor_metrics[metric] = {
                        "threshold": float(threshold),
                        "trend": info["trend"]
                    }

                new_pattern = IncidentPattern(
                    pattern_id=pattern_id,
                    pattern_type=pred_type,
                    description=f"Learned from incident {incident.get('id')}: {incident.get('title')}",
                    precursor_metrics=precursor_metrics,
                    time_window_minutes=30,
                    historical_occurrences=1,
                    true_positive_rate=0.5,
                    false_positive_rate=0.5,
                    last_seen=datetime.utcnow()
                )
                self.learned_patterns[pattern_id] = new_pattern

    def _infer_prediction_type(self, incident: Dict[str, Any]) -> PredictionType:
        """Infer prediction type from incident characteristics."""
        domain = incident.get("domain", "")
        root_cause = incident.get("root_cause", "").lower()
        title = incident.get("title", "").lower()

        if "drift" in root_cause or "drift" in title:
            return PredictionType.DRIFT
        elif "memory" in root_cause or "oom" in root_cause:
            return PredictionType.RESOURCE_EXHAUSTION
        elif "latency" in root_cause or "slow" in title:
            return PredictionType.LATENCY_DEGRADATION
        elif "error" in root_cause or "5xx" in root_cause:
            return PredictionType.ERROR_RATE_SPIKE
        elif "cascad" in root_cause or "dependen" in root_cause:
            return PredictionType.CASCADING_FAILURE
        elif "capacit" in root_cause or "resource" in root_cause:
            return PredictionType.CAPACITY_SATURATION

        # Default based on domain
        if domain == "ML_MODEL":
            return PredictionType.DRIFT
        elif domain == "DATA_PIPELINE":
            return PredictionType.RESOURCE_EXHAUSTION

        return PredictionType.LATENCY_DEGRADATION


# Singleton instance
_predictor = None


def get_incident_predictor(memory_store=None) -> IncidentPredictor:
    """Get or create the global incident predictor instance."""
    global _predictor
    if _predictor is None:
        _predictor = IncidentPredictor(memory_store)
    return _predictor