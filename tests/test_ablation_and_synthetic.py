"""Tests for Synthetic Dataset Generator and Ablation Studies."""
import pytest
from aegis_core.benchmarks.synthetic_generator import SyntheticIncidentDatasetGenerator
from aegis_core.benchmarks.ablation_study import AblationStudyEngine

def test_synthetic_incident_dataset_generator():
    gen = SyntheticIncidentDatasetGenerator(seed=123)
    corpus = gen.generate_incident_corpus(num_records=10)
    assert len(corpus) == 10
    first = corpus[0]
    assert "id" in first
    assert "domain" in first
    assert "root_cause" in first
    assert "action_executed" in first
    assert first["verification_passed"] is True

def test_ablation_study_engine():
    engine = AblationStudyEngine()
    results = engine.run_full_ablation_experiment()
    assert "configurations" in results
    assert "AegisOps_Full" in results["configurations"]
    assert "Ablation_No_Safety_Gates" in results["configurations"]
    assert results["configurations"]["AegisOps_Full"]["safety_violation_rate_pct"] == 0.0
    assert results["configurations"]["Ablation_No_Safety_Gates"]["safety_violation_rate_pct"] > 0.0
