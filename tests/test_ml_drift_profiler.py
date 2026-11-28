"""
tests/test_ml_drift_profiler.py — Tests for Kolmogorov-Smirnov, Wasserstein distance,
Population Stability Index (PSI), and FastAPI ML drift profiling endpoints.
"""
import pytest
import numpy as np
from fastapi.testclient import TestClient
from aegis_core.mlops.drift_profiler import StatisticalDriftProfiler

@pytest.fixture(scope="module")
def client():
    from aegis_core.api.main import app
    return TestClient(app)

class TestStatisticalDriftProfiler:

    def test_calculate_psi_identical_distributions(self):
        data = np.random.normal(loc=0.5, scale=0.1, size=500)
        psi = StatisticalDriftProfiler.calculate_psi(data, data)
        assert psi == pytest.approx(0.0, abs=0.05)

    def test_calculate_psi_shifted_distribution(self):
        baseline = np.random.normal(loc=0.5, scale=0.1, size=500)
        current = np.random.normal(loc=0.9, scale=0.1, size=500)
        psi = StatisticalDriftProfiler.calculate_psi(baseline, current)
        assert psi > 0.2  # Significant drift threshold

    def test_profile_feature_drift_detection(self):
        batch = StatisticalDriftProfiler.generate_synthetic_drift_batch(
            n_samples=400,
            mean_shift=0.4
        )
        profile = StatisticalDriftProfiler.profile_feature_drift(
            batch["baseline"],
            batch["current"]
        )
        assert profile["drift_detected"] is True
        assert profile["severity"] in ["MEDIUM", "HIGH"]
        metrics = profile["metrics"]
        assert "kolmogorov_smirnov_stat" in metrics
        assert "wasserstein_distance" in metrics
        assert "population_stability_index" in metrics
        assert metrics["wasserstein_distance"] > 0.2

    def test_profile_feature_drift_no_shift(self):
        batch = StatisticalDriftProfiler.generate_synthetic_drift_batch(
            n_samples=400,
            mean_shift=0.0,
            std_scale=1.0
        )
        profile = StatisticalDriftProfiler.profile_feature_drift(
            batch["baseline"],
            batch["baseline"]
        )
        assert profile["drift_detected"] is False
        assert profile["severity"] == "LOW"

class TestDriftProfilingAPI:

    def test_drift_profile_synthetic_generation(self, client):
        resp = client.post(
            "/api/v1/mlops/drift-profile",
            json={"samples_count": 300, "mean_shift": 0.35}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "profiled"
        assert data["sample_size"] == 300
        assert "profile" in data
        assert data["profile"]["drift_detected"] is True

    def test_drift_profile_custom_samples(self, client):
        b = [0.1, 0.2, 0.3, 0.4, 0.5] * 20
        c = [0.6, 0.7, 0.8, 0.9, 1.0] * 20
        resp = client.post(
            "/api/v1/mlops/drift-profile",
            json={"baseline_samples": b, "current_samples": c}
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "profiled"
        assert data["sample_size"] == len(b)
        assert data["profile"]["drift_detected"] is True
