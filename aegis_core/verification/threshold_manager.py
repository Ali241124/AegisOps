from aegis_core.db.models import ServiceMetricsBaseline

class ThresholdManager:
    @staticmethod
    def _get_dynamic_threshold(service_id: str, metric_type: str) -> float:
        """Get dynamic threshold with 15% buffer, fallback to static defaults."""
        # Fetch 95th percentile baseline from DB
        baseline = ServiceMetricsBaseline.get_baseline(service_id, metric_type)
        return baseline * 1.15  # Allow 15% buffer