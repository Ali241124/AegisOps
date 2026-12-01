"""AegisOps One-Click Platform Runner.
Starts target microservices and the core AegisOps platform concurrently.
"""
import subprocess
import sys
import time
import os

def run():
    print("="*65)
    print("Starting AegisOps Autonomous Platform & Target Services...")
    print("="*65)

    env = os.environ.copy()
    env["PYTHONPATH"] = "."
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"

    # 1. Start Target Recommendation Service (port 8001)
    p_model = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "target_services.models.recommendation_service:app", "--port", "8001", "--host", "127.0.0.1"],
        env=env
    )
    print("Target Recommendation Service running on http://127.0.0.1:8001")

    # 2. Start Target Chatbot Service (port 8002)
    p_chat = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "target_services.chatbot.chatbot_service:app", "--port", "8002", "--host", "127.0.0.1"],
        env=env
    )
    print("Target Chatbot Service running on http://127.0.0.1:8002")

    time.sleep(2)

    # 3. Start Core AegisOps Platform (port 8000)
    print("Launching AegisOps Platform API & UI on http://127.0.0.1:8000 ...")
    try:
        p_platform = subprocess.run(
            [sys.executable, "-m", "uvicorn", "aegis_core.api.main:app", "--port", "8000", "--host", "127.0.0.1"],
            env=env
        )
    except KeyboardInterrupt:
        print("\nStopping services...")
    finally:
        p_model.terminate()
        p_chat.terminate()
        print("All AegisOps processes gracefully terminated.")

if __name__ == "__main__":
    run()
