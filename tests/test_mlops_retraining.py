"""Tests for Automated MLOps Model Retraining, Model Registry, and Artifact Promotion."""
import pytest
from aegis_core.mlops.retraining_engine import ModelRegistry, AutomatedRetrainingPipeline

def test_model_registry_initial_state():
    registry = ModelRegistry()
    assert registry.active_production_version == "v1.0.0-production"
    assert registry.models["v1.0.0-production"]["stage"] == "PRODUCTION"

def test_automated_retraining_and_promotion_lifecycle():
    registry = ModelRegistry()
    pipeline = AutomatedRetrainingPipeline(registry=registry)

    # Trigger retraining due to drifted mean = 1.85
    success, message, details = pipeline.trigger_retraining_workflow(current_drift_mean=1.85)

    assert success is True
    assert "Successfully retrained" in message
    assert details["promoted"] is True
    assert details["accuracy"] >= 0.85

    # Confirm registry promoted candidate to production and archived older model
    new_version = details["version"]
    assert registry.active_production_version == new_version
    assert registry.models[new_version]["stage"] == "PRODUCTION"
    assert registry.models["v1.0.0-production"]["stage"] == "ARCHIVED"
