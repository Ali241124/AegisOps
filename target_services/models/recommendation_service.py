"""Target Recommendation Engine Service.
Simulates a live ML inference service with telemetry, drift tracking, and chaos hooks.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time
import random
import numpy as np

app = FastAPI(title="Target Recommendation Service", version="1.0.0")

class InferenceRequest(BaseModel):
    user_id: str
    features: list[float]

# Service runtime state
STATE = {
    "model_version": "v1.0.0-production",
    "is_healthy": True,
    "injected_latency_sec": 0.0,
    "injected_drift": False,
    "injected_error_rate": 0.0,
    "baseline_feature_mean": 0.5,
    "current_feature_mean": 0.5,
    "total_requests": 0,
    "total_errors": 0,
    "last_latencies_ms": []
}

@app.get("/health")
def health():
    return {
        "status": "ok" if STATE["is_healthy"] else "degraded",
        "model_version": STATE["model_version"],
        "injected_drift": STATE["injected_drift"]
    }

@app.get("/metrics")
def metrics():
    avg_lat = (
        sum(STATE["last_latencies_ms"][-50:]) / len(STATE["last_latencies_ms"][-50:])
        if STATE["last_latencies_ms"]
        else 15.0
    )
    return {
        "service": "recommendation-service",
        "model_version": STATE["model_version"],
        "avg_latency_ms": round(avg_lat, 2),
        "error_rate": round(STATE["total_errors"] / max(STATE["total_requests"], 1), 4),
        "feature_mean": STATE["current_feature_mean"],
        "baseline_feature_mean": STATE["baseline_feature_mean"],
        "drift_detected": abs(STATE["current_feature_mean"] - STATE["baseline_feature_mean"]) > 0.3
    }

@app.post("/predict")
def predict(req: InferenceRequest):
    STATE["total_requests"] += 1
    start_time = time.time()
    
    # Simulate chaos latency
    if STATE["injected_latency_sec"] > 0:
        time.sleep(STATE["injected_latency_sec"])
        
    # Simulate random errors if injected
    if STATE["injected_error_rate"] > 0 and random.random() < STATE["injected_error_rate"]:
        STATE["total_errors"] += 1
        raise HTTPException(status_code=500, detail="Internal ML Inference Exception")
        
    # Drift feature tracking
    if req.features:
        observed_mean = sum(req.features) / len(req.features)
        # Update rolling current mean
        STATE["current_feature_mean"] = round(0.9 * STATE["current_feature_mean"] + 0.1 * observed_mean, 3)

    # Mock predictions
    score = random.uniform(0.7, 0.99)
    # If drift injected, quality drops
    if STATE["injected_drift"]:
        score = random.uniform(0.1, 0.4)

    latency_ms = (time.time() - start_time) * 1000.0
    STATE["last_latencies_ms"].append(latency_ms)
    if len(STATE["last_latencies_ms"]) > 200:
        STATE["last_latencies_ms"] = STATE["last_latencies_ms"][-200:]

    return {
        "user_id": req.user_id,
        "recommendations": [f"item_{i}" for i in range(1, 4)],
        "confidence_score": round(score, 3),
        "model_version": STATE["model_version"],
        "latency_ms": round(latency_ms, 2)
    }

# ----------------- Chaos & Remediation Management Endpoints ----------------- #

@app.post("/chaos/inject-drift")
def inject_drift(drift: bool = True):
    STATE["injected_drift"] = drift
    if drift:
        STATE["current_feature_mean"] = 1.85  # Massive drift away from 0.5 baseline
    else:
        STATE["current_feature_mean"] = 0.5
    return {"status": "success", "injected_drift": STATE["injected_drift"]}

@app.post("/chaos/inject-latency")
def inject_latency(latency_sec: float = 1.5):
    STATE["injected_latency_sec"] = latency_sec
    return {"status": "success", "injected_latency_sec": latency_sec}

@app.post("/chaos/inject-errors")
def inject_errors(rate: float = 0.6):
    STATE["injected_error_rate"] = rate
    return {"status": "success", "injected_error_rate": rate}

@app.post("/admin/reset")
def reset_state():
    STATE["injected_latency_sec"] = 0.0
    STATE["injected_drift"] = False
    STATE["injected_error_rate"] = 0.0
    STATE["current_feature_mean"] = 0.5
    STATE["is_healthy"] = True
    return {"status": "reset_completed", "state": STATE}

@app.post("/admin/deploy-model")
def deploy_model(version: str):
    STATE["model_version"] = version
    # Deploying a healthy model resets drift and errors
    STATE["injected_drift"] = False
    STATE["current_feature_mean"] = 0.5
    return {"status": "model_deployed", "model_version": version}
