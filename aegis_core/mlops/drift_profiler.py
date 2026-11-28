"""Covariate & Statistical Feature Drift Profiling Simulator for AegisOps.
Enables generating synthetic baseline vs. production inference feature distributions,
computing statistical divergence (Empirical KS distance, Wasserstein distance via 1D sort, Population Stability Index),
and assessing dataset shift severity with zero-dependency pure Python/NumPy logic.
"""
from typing import Dict, Any, List, Optional
import numpy as np
import math

class StatisticalDriftProfiler:
    """Profiles and measures covariate feature drift and distribution shifts."""

    @staticmethod
    def calculate_psi(baseline: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
        """Computes Population Stability Index (PSI) between baseline and current distributions."""
        if len(baseline) == 0 or len(current) == 0:
            return 0.0

        quantiles = np.linspace(0, 100, bins + 1)
        bin_edges = np.percentile(baseline, quantiles)
        bin_edges = np.unique(bin_edges)

        if len(bin_edges) < 2:
            return 0.0

        bin_edges[0] = min(bin_edges[0], np.min(current)) - 1e-5
        bin_edges[-1] = max(bin_edges[-1], np.max(current)) + 1e-5

        baseline_counts, _ = np.histogram(baseline, bins=bin_edges)
        current_counts, _ = np.histogram(current, bins=bin_edges)

        eps = 1e-4
        b_pct = (baseline_counts / len(baseline)) + eps
        c_pct = (current_counts / len(current)) + eps

        b_pct /= np.sum(b_pct)
        c_pct /= np.sum(c_pct)

        psi = np.sum((c_pct - b_pct) * np.log(c_pct / b_pct))
        return float(round(psi, 4))

    @staticmethod
    def calculate_wasserstein(u: np.ndarray, v: np.ndarray) -> float:
        """Computes 1D Wasserstein distance between two 1D distributions using sorted arrays."""
        if len(u) == 0 or len(v) == 0:
            return 0.0
        # If lengths are equal or interpolated, the 1-Wasserstein metric is the mean absolute quantile distance
        quantiles = np.linspace(0, 1, 100)
        u_q = np.quantile(u, quantiles)
        v_q = np.quantile(v, quantiles)
        return float(round(np.mean(np.abs(u_q - v_q)), 4))

    @staticmethod
    def calculate_ks_2samp(u: np.ndarray, v: np.ndarray) -> (float, float):
        """Computes empirical two-sample Kolmogorov-Smirnov test statistic and approximate p-value."""
        n1 = len(u)
        n2 = len(v)
        if n1 == 0 or n2 == 0:
            return 0.0, 1.0

        u_sorted = np.sort(u)
        v_sorted = np.sort(v)

        data_all = np.concatenate([u_sorted, v_sorted])
        cdf1 = np.searchsorted(u_sorted, data_all, side='right') / n1
        cdf2 = np.searchsorted(v_sorted, data_all, side='right') / n2

        ks_stat = float(np.max(np.abs(cdf1 - cdf2)))

        # Approximate p-value using asymptotic Kolmogorov distribution
        en = math.sqrt(n1 * n2 / (n1 + n2))
        lambda_val = (en + 0.12 + 0.11 / en) * ks_stat
        if lambda_val <= 0.0:
            p_val = 1.0
        else:
            # 2 * sum_{j=1}^inf (-1)^{j-1} exp(-2 j^2 lambda^2)
            terms = [((-1)**(j - 1)) * math.exp(-2 * (j**2) * (lambda_val**2)) for j in range(1, 10)]
            p_val = float(max(0.0, min(1.0, 2.0 * sum(terms))))

        return float(round(ks_stat, 4)), float(round(p_val, 5))

    @staticmethod
    def profile_feature_drift(
        baseline_samples: List[float],
        current_samples: List[float]
    ) -> Dict[str, Any]:
        """Calculates KS-test, Wasserstein metric, PSI, and classification of drift severity."""
        b_arr = np.array(baseline_samples, dtype=float)
        c_arr = np.array(current_samples, dtype=float)

        ks_stat, p_val = StatisticalDriftProfiler.calculate_ks_2samp(b_arr, c_arr)
        wasserstein = StatisticalDriftProfiler.calculate_wasserstein(b_arr, c_arr)
        psi = StatisticalDriftProfiler.calculate_psi(b_arr, c_arr)

        b_mean = float(np.mean(b_arr))
        c_mean = float(np.mean(c_arr))
        b_std = float(np.std(b_arr))
        c_std = float(np.std(c_arr))

        # Drift severity evaluation
        if psi >= 0.2 or p_val < 0.01:
            severity = "HIGH"
            drift_detected = True
        elif psi >= 0.1 or p_val < 0.05:
            severity = "MEDIUM"
            drift_detected = True
        else:
            severity = "LOW"
            drift_detected = False

        return {
            "drift_detected": drift_detected,
            "severity": severity,
            "metrics": {
                "kolmogorov_smirnov_stat": ks_stat,
                "p_value": p_val,
                "wasserstein_distance": wasserstein,
                "population_stability_index": psi,
                "baseline_mean": round(b_mean, 4),
                "current_mean": round(c_mean, 4),
                "baseline_std": round(b_std, 4),
                "current_std": round(c_std, 4),
                "mean_shift_delta": round(abs(c_mean - b_mean), 4)
            }
        }

    @staticmethod
    def generate_synthetic_drift_batch(
        n_samples: int = 500,
        mean_shift: float = 0.35,
        std_scale: float = 1.2
    ) -> Dict[str, List[float]]:
        """Generates paired baseline and perturbed production distributions for profiling."""
        np.random.seed(42)
        baseline = np.random.normal(loc=0.5, scale=0.15, size=n_samples).tolist()
        current = np.random.normal(loc=0.5 + mean_shift, scale=0.15 * std_scale, size=n_samples).tolist()
        return {
            "baseline": [round(float(x), 4) for x in baseline],
            "current": [round(float(x), 4) for x in current]
        }
