from aegis_core.db.models import ServiceMetricsBaseline

class ThresholdManager:
    @staticmethod
    def _get_dynamic_threshold(service_id: str, metric_type: str) -> float:
        # Fetch 95th percentile baseline from DB
        baseline = ServiceMetricsBaseline.get_baseline(service_id, metric_type)
        return baseline * 1.15  # Allow 15% buffer

        # Fallback to static values if no baseline
        if metric_type == 'drift': return 0.35
        if metric_type == 'error_rate': return 0.05