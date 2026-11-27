"""Interactive Command-Line Demonstration Script for AegisOps.
Simulates a live multi-incident chaos scenario, demonstrating detection,
agentic investigation, safety validation, remediation, and verification in real-time.
Supports both live HTTP server mode (port 8000) and standalone in-process mode via TestClient.
"""
import time
import requests
from fastapi.testclient import TestClient
from aegis_core.api.main import app

BASE_URL = "http://localhost:8000"

def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")

class DemoClient:
    def __init__(self):
        self.live = False
        try:
            res = requests.get(f"{BASE_URL}/health", timeout=1)
            if res.status_code == 200:
                self.live = True
        except Exception:
            self.live = False

        if not self.live:
            self.client = TestClient(app)

    def get(self, path: str):
        if self.live:
            return requests.get(f"{BASE_URL}{path}", timeout=5)
        return self.client.get(path)

    def post(self, path: str, json: dict = None):
        if self.live:
            return requests.post(f"{BASE_URL}{path}", json=json, timeout=5)
        return self.client.post(path, json=json)

def run_demo():
    print("="*65)
    print("🛡️  AegisOps Live Closed-Loop Remediation Demo")
    print("="*65)

    client = DemoClient()
    mode = "Live HTTP Server (localhost:8000)" if client.live else "In-Process Test Runtime"
    log(f"Runtime Mode: {mode}")

    # 1. Health Check
    res = client.get("/health")
    if res.status_code != 200:
        print("❌ Health check failed.")
        return
    log("✅ Platform healthy. Autonomous daemon & safety gatekeepers active.")

    # 2. Inject Scenario 1: ML Model Drift
    print("\n--- [Scenario 1: ML Model Concept & Distribution Drift] ---")
    log("Injecting purchasing behavior drift into recommendation service...")
    res = client.post("/api/v1/chaos/inject", json={"scenario": "drift"}).json()
    log(f"Status: {res.get('status')} | Scenario: {res.get('scenario')}")

    incidents = client.get("/api/v1/incidents").json().get("incidents", [])
    if incidents:
        latest = incidents[-1]
        log(f"⚡ Anomaly Caught: {latest.get('title')}")
        log(f"🔍 Root Cause: {latest.get('root_cause')}")
        log(f"🛠️  Remediation Action: {latest.get('action_executed')}")
        log(f"✅ Closed-Loop Verification: {'PASSED' if latest.get('verification_passed') else 'FAILED'}")

    # 3. Inject Scenario 2: LLMOps Upstream Outage
    print("\n--- [Scenario 2: LLM Provider HTTP 503 Rate-Limit Outage] ---")
    log("Injecting upstream 503 outage into chatbot service...")
    res = client.post("/api/v1/chaos/inject", json={"scenario": "llm_outage"}).json()
    log(f"Status: {res.get('status')} | Scenario: {res.get('scenario')}")

    incidents = client.get("/api/v1/incidents").json().get("incidents", [])
    if incidents:
        latest = incidents[-1]
        log(f"⚡ Anomaly Caught: {latest.get('title')}")
        log(f"🔍 Root Cause: {latest.get('root_cause')}")
        log(f"🛠️  Remediation Action: {latest.get('action_executed')}")
        log(f"✅ Closed-Loop Verification: {'PASSED' if latest.get('verification_passed') else 'FAILED'}")

    # 4. Inject Scenario 3: Memory Pressure & Latency Spike
    print("\n--- [Scenario 3: Memory Pressure & Latency Spike] ---")
    log("Injecting memory leak and latency spike...")
    res = client.post("/api/v1/chaos/inject", json={"scenario": "memory_leak"}).json()
    log(f"Status: {res.get('status')} | Scenario: {res.get('scenario')}")

    # 5. Check Semantic Memory & Benchmarks
    print("\n--- [Incident Intelligence & Benchmarks] ---")
    mem = client.get("/api/v1/memory").json()
    log(f"🧠 Total Historical Resolutions in Semantic Memory: {mem.get('total_memory_records')}")

    benchmarks = client.get("/api/v1/benchmarks/latest").json()
    aegis_mttr = benchmarks["aegisops"]["mttr_sec"]
    base_mttr = benchmarks["baseline_traditional"]["mttr_sec"]
    reduc = benchmarks["improvement"]["mttr_reduction_pct"]
    log(f"📊 Benchmark Comparison: AegisOps MTTR = {aegis_mttr}s vs Baseline MTTR = {base_mttr}s ({reduc}% faster)")

    # Reset services
    client.post("/api/v1/chaos/inject", json={"scenario": "reset"})
    log("🧹 Target services reset to baseline healthy state.")

    print("\n" + "="*65)
    print("🎉 Live Demonstration Successfully Completed!")
    print("="*65)

if __name__ == "__main__":
    run_demo()
