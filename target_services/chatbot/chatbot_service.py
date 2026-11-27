"""Target LLM Chatbot Service.
Simulates an LLM application with token tracking, latency, error monitoring, and fallback routing.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time
import random

app = FastAPI(title="Target LLM Chatbot Service", version="1.0.0")

class ChatRequest(BaseModel):
    prompt: str
    user_id: str

STATE = {
    "active_provider": "primary-provider-fast",
    "fallback_provider": "fallback-provider-resilient",
    "injected_failure": False,
    "injected_timeout": False,
    "total_queries": 0,
    "failed_queries": 0,
    "avg_latency_ms": 120.0
}

@app.get("/metrics")
def chatbot_metrics():
    return {
        "service": "llm-chatbot",
        "active_provider": STATE["active_provider"],
        "total_queries": STATE["total_queries"],
        "error_rate": round(STATE["failed_queries"] / max(STATE["total_queries"], 1), 4),
        "avg_latency_ms": STATE["avg_latency_ms"]
    }

@app.post("/chat")
def chat(req: ChatRequest):
    STATE["total_queries"] += 1
    start = time.time()
    
    if STATE["injected_timeout"]:
        time.sleep(2.0)
        
    if STATE["injected_failure"] and STATE["active_provider"] == "primary-provider-fast":
        STATE["failed_queries"] += 1
        raise HTTPException(status_code=503, detail="LLM Provider Rate Limited / Service Unavailable (429/503)")
        
    latency = (time.time() - start) * 1000.0
    STATE["avg_latency_ms"] = round(0.8 * STATE["avg_latency_ms"] + 0.2 * latency, 2)
    
    return {
        "reply": f"Response generated for: {req.prompt[:30]}...",
        "provider": STATE["active_provider"],
        "tokens_used": random.randint(50, 150),
        "latency_ms": round(latency, 2)
    }

# ----------------- Chaos & Remediation Endpoints ----------------- #

@app.post("/chaos/inject-failure")
def inject_failure(fail: bool = True):
    STATE["injected_failure"] = fail
    return {"status": "success", "injected_failure": fail}

@app.post("/admin/switch-provider")
def switch_provider(provider: str):
    STATE["active_provider"] = provider
    return {"status": "provider_switched", "current_provider": STATE["active_provider"]}

@app.post("/admin/reset")
def reset_chatbot():
    STATE["active_provider"] = "primary-provider-fast"
    STATE["injected_failure"] = False
    STATE["injected_timeout"] = False
    return {"status": "reset_completed"}
