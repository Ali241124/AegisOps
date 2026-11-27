"""Synthetic Incident Dataset Generator for AegisOps.
Synthesizes realistic production failure datasets covering:
- Scenario 1: ML Model Feature / Concept Drift
- Scenario 2: Infrastructure Worker Memory & Latency Stalls
- Scenario 3: LLMOps Upstream 503 Outages & Token Limit Exhaustion
- Scenario 4: Database Connection Pool Exhaustion & Deadlocks
- Scenario 5: Data Pipeline Missing Schema & Batch Truncation
"""
import json
import random
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any

class SyntheticIncidentDatasetGenerator:
    def __init__(self, seed: int = 42):
        random.seed(seed)

    def generate_incident_corpus(self, num_records: int = 25) -> List[Dict[str, Any]]:
        scenarios = [
            {
                "domain": "ML_MODEL",
                "title": "Severe recommendation distribution drift",
                "symptoms": ["Feature drift delta = 1.85", "Purchasing behavior shift", "Prediction confidence drop"],
                "root_cause": "Customer purchasing behavior changed post-holiday sales event.",
                "action": "deploy_validated_model",
                "risk": "MEDIUM",
                "severity": "HIGH",
                "recovery_time_sec": 1.2
            },
            {
                "domain": "LLMOPS",
                "title": "Primary LLM provider 503 rate-limit outage",
                "symptoms": ["Error rate spike = 68%", "Upstream provider HTTP 503", "Average latency = 2100ms"],
                "root_cause": "Primary cloud LLM provider regional API outage.",
                "action": "switch_llm_provider",
                "risk": "LOW",
                "severity": "HIGH",
                "recovery_time_sec": 0.8
            },
            {
                "domain": "INFRASTRUCTURE",
                "title": "Inference worker deadlock & latency spike",
                "symptoms": ["p99 latency = 2450ms", "CPU threshold breached (94%)", "Worker process stalled"],
                "root_cause": "Thread starvation under heavy concurrent request spike.",
                "action": "restart_stateless_service",
                "risk": "LOW",
                "severity": "HIGH",
                "recovery_time_sec": 1.4
            },
            {
                "domain": "DATABASE",
                "title": "PostgreSQL connection pool exhaustion",
                "symptoms": ["Active connections = 99/100", "Query wait timeout > 10s", "Pool timeout errors"],
                "root_cause": "Unclosed database session leak in analytics worker.",
                "action": "restart_stateless_service",
                "risk": "LOW",
                "severity": "CRITICAL",
                "recovery_time_sec": 1.6
            },
            {
                "domain": "DATA_PIPELINE",
                "title": "Training data schema violation and truncation",
                "symptoms": ["Missing feature columns (4/12)", "Batch size = 120 (expected 5000)", "Null rate = 45%"],
                "root_cause": "Upstream scraper parsing error following third-party web update.",
                "action": "isolate_corrupt_batch",
                "risk": "LOW",
                "severity": "MEDIUM",
                "recovery_time_sec": 0.9
            }
        ]

        corpus = []
        base_time = datetime.utcnow() - timedelta(days=7)

        for i in range(num_records):
            template = random.choice(scenarios)
            timestamp = base_time + timedelta(hours=i * (168 / num_records))
            inc_id = f"INC-SYNTH-{uuid.uuid4().hex[:6].upper()}"
            record = {
                "id": inc_id,
                "timestamp": timestamp.isoformat() + "Z",
                "domain": template["domain"],
                "severity": template["severity"],
                "title": f"[{template['domain']}] {template['title']} #{i+1}",
                "description": " | ".join(template["symptoms"]),
                "evidence": {
                    "symptoms": template["symptoms"],
                    "synthetic_id": inc_id
                },
                "root_cause": template["root_cause"],
                "remediation_plan": {
                    "proposed_action": template["action"],
                    "risk_level": template["risk"]
                },
                "action_executed": template["action"],
                "verification_passed": True,
                "mttr_seconds": template["recovery_time_sec"] + round(random.uniform(-0.15, 0.25), 2)
            }
            corpus.append(record)

        return corpus

    def export_to_json(self, output_path: str = "data/synthetic_incidents/incident_corpus.json") -> str:
        data = self.generate_incident_corpus(30)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return output_path
