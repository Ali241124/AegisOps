# AegisOps: Autonomous Closed-Loop Incident Remediation & Self-Healing ML Platform
**Agentic AI + AIOps + LLMOps + MLOps**

---

## 🎯 Architecture Overview
AegisOps monitors software, machine learning services, and LLM endpoints, detects failures/drift, performs agentic root cause investigation, safely plans and executes corrective remediation, and verifies recovery in a closed feedback loop.

### 🔄 The Closed-Loop Lifecycle
1. **Monitoring & Observability**: Telemetry ingestion across Metrics, Logs, Traces, and Model/Prompt Drift.
2. **Anomaly & Incident Detection**: Statistical & Isolation Forest anomaly detectors emit structured incidents.
3. **Agentic Investigation**: Orchestrator delegates to specialized diagnostic agents to gather telemetry traces and pinpoint root causes.
4. **Root Cause Analysis & Planning**: Formulates evidence-grounded remediation actions.
5. **Safety & Policy Validation**: Deterministic risk scoring and gatekeeper approval engine.
6. **Remediation Execution**: Executes approved safe actions (restarts, model rollback, traffic shaping, prompt/fallback routing).
7. **Recovery Verification**: Closed-loop verification confirming SLO restoration or triggering immediate rollback.
8. **Incident Memory & Self-Improving Policies**: Semantic memory of past incidents via vector search to accelerate resolution and refine policy ranks.

---

## 📁 Repository Directory Structure

```
AegisOps/
├── aegis_core/                     # Core autonomous platform
│   ├── agents/                   # Multi-agent LangGraph orchestrators & workers
│   │   ├── orchestrator.py       # Lifecycle workflow coordinator
│   │   ├── monitoring_agent.py   # Telemetry & metric gatherer
│   │   ├── investigation_agent.py# Log/trace diagnostic agent
│   │   ├── ml_diagnosis_agent.py # Drift & inference failure agent
│   │   ├── remediation_agent.py  # Fix executor
│   │   ├── safety_agent.py       # Deterministic policy/risk validator
│   │   └── verification_agent.py # Recovery & rollback tester
│   ├── anomaly_detection/        # Statistical & ML anomaly detection engines
│   ├── api/                      # Platform REST API (FastAPI)
│   ├── core/                     # Configuration, schemas, and shared types
│   ├── db/                       # Incident persistence & PostgreSQL models
│   ├── memory/                   # ChromaDB semantic incident retrieval & memory
│   ├── monitoring/               # Prometheus / OpenTelemetry collectors
│   ├── remediation/              # Action runbooks & execution drivers
│   ├── safety/                   # Safety policy matrix and risk scoring engine
│   └── verification/             # Post-remediation SLO recovery verification
│
├── target_services/              # Realistic target microservices monitored by AegisOps
│   ├── api/                      # Target FastAPI backend
│   ├── chatbot/                  # LLMOps target (chatbot with fallback/latency tracking)
│   ├── models/                   # MLOps target (recommendation & inference engine)
│   ├── database/                 # Target PostgreSQL & connection pools
│   └── pipeline/                 # Data ingestion & ETL pipeline
│
├── chaos/                        # Fault injection & chaos engineering suite
│   ├── inject_model_drift.py     # Drift simulator
│   ├── inject_latency.py         # Network/API delay injector
│   ├── inject_db_exhaustion.py   # Connection pool exhaustion
│   └── inject_llm_failure.py     # Token limit & rate limit injector
│
├── deployments/                  # Docker Compose & observability deployment files
│   ├── docker/                   # Dockerfiles
│   ├── prometheus/               # Prometheus alerting & scrape configs
│   └── grafana/                  # Provisioned dashboards
│
├── configs/                      # Environment settings & remediation policies
├── data/                         # Synthetic incidents, benchmarks, and vector DB data
├── tests/                        # Pytest suite (unit, integration, and chaos recovery)
└── frontend/                     # Incident timeline & human-in-the-loop dashboard
```

---

## 🚀 Quickstart
1. **Configure Environment**:
   ```bash
   cp configs/default.env .env
   ```
2. **Install Requirements**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run Platform API**:
   ```bash
   uvicorn platform.api.main:app --reload --port 8000
   ```
