"""Interactive Command-Line Demonstration Script for AegisOps.
Simulates a live multi-incident chaos scenario, demonstrating detection,
agentic investigation, safety validation, remediation, and verification in real-time.
"""
import time
import requests

BASE_URL = "http://localhost:8000"

def log(msg: str):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")

def run_demo():
    print("="*65)
    print("🛡️  AegisOps Live Closed-Loop Remediation Demo")
    print("="*65)

    # 1. Health Check
    try:
        res = requests.get(f"{BASE_URL}/health", timeout=3)
        if res.status_code != 200:
            print(f"❌ Platform not accessible at {BASE_URL}. Ensure it is running.")
            return
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return

    log("✅ Platform healthy. Autonomous background daemon active.")

    # 2. Inject Scenario 1: ML Model Drift
    print("\n--- [Scenario 1: ML Model Concept & Distribution Drift] ---")
    log("Injecting purchasing behavior drift into recommendation service...")
    res = requests.post(f"{BASE_URL}/api/v1/chaos/inject", json={"scenario": "drift"}, timeout=5).json()
    log(f"Status: {res.get('status')} | Scenario: {res.get('scenario')}")

    time.sleep(1)
    incidents = requests.get(f"{BASE_URL}/api/v1/incidents").json().get("incidents", [])
    if incidents:
        latest = incidents[-1]
        log(f"⚡ Anomaly Caught: {latest.get('title')}")
        log(f"🔍 Root Cause: {latest.get('root_cause')}")
        log(f"🛠️  Remediation Action: {latest.get('action_executed')}")
        log(f"✅ Closed-Loop Verification: {'PASSED' if latest.get('verification_passed') else 'FAILED'}")

    # 3. Inject Scenario 2: LLMOps Upstream Outage
    print("\n--- [Scenario 2: LLM Provider HTTP 503 Rate-Limit Outage] ---")
    log("Injecting upstream 503 outage into chatbot service...")
    res = requests.post(f"{BASE_URL}/api/v1/chaos/inject", json={"scenario": "llm_outage"}, timeout=5).json()
    log(f"Status: {res.get('status')} | Scenario: {res.get('scenario')}")

    time.sleep(1)
    incidents = requests.get(f"{BASE_URL}/api/v1/incidents").json().get("incidents", [])
    if incidents:
        latest = incidents[-1]
        log(f"⚡ Anomaly Caught: {latest.get('title')}")
        log(f"🔍 Root Cause: {latest.get('root_cause')}")
        log(f"🛠️  Remediation Action: {latest.get('action_executed')}")
        log(f"✅ Closed-Loop Verification: {'PASSED' if latest.get('verification_passed') else 'FAILED'}")

    # 4. Check Semantic Memory & Benchmarks
    print("\n--- [Incident Intelligence & Benchmarks] ---")
    mem = requests.get(f"{BASE_URL}/api/v1/memory").json()
    log(f"🧠 Total Historical Resolutions in Semantic Memory: {mem.get('total_memory_records')}")

    benchmarks = requests.get(f"{BASE_URL}/api/v1/benchmarks/latest").json()
    aegis_mttr = benchmarks["aegisops"]["mttr_sec"]
    base_mttr = benchmarks["baseline_traditional"]["mttr_sec"]
    reduc = benchmarks["improvement"]["mttr_reduction_pct"]
    log(f"📊 Benchmark Comparison: AegisOps MTTR = {aegis_mttr}s vs Baseline MTTR = {base_mttr}s ({reduc}% faster)")

    print("\n" + "="*65)
    print("🎉 Live Demonstration Successfully Completed!")
    print("="*65)

if __name__ == "__main__":
    run_demo()
