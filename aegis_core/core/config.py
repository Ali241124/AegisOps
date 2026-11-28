"""AegisOps Core Settings."""
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    APP_NAME: str = "AegisOps"
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    TARGET_API_URL: str = "http://localhost:8001"
    TARGET_CHATBOT_URL: str = "http://localhost:8002"
    TARGET_MODEL_URL: str = "http://localhost:8003"
    
    PROMETHEUS_URL: str = "http://localhost:9090"
    GRAFANA_URL: str = "http://localhost:3000"
    
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    LLM_MODEL: str = "qwen2.5:1.5b"
    
    DATABASE_URL: str = "sqlite:///./aegisops.db"
    CHROMADB_PATH: str = "./data/chromadb"
    
    ENABLE_AUTONOMOUS_REMEDIATION: bool = True
    REQUIRE_HUMAN_APPROVAL_HIGH_RISK: bool = True
    MAX_REMEDIATION_RETRIES: int = 2

    # ── LLM Provider Configuration ────────────────────────────────────────────
    LLM_PROVIDER: str = "auto"         # auto | gemini | openai | anthropic | ollama
    GEMINI_API_KEY: str = ""           # Set via env: GEMINI_API_KEY
    GEMINI_MODEL: str = "gemini-2.0-flash"
    OPENAI_API_KEY: str = ""           # Set via env: OPENAI_API_KEY
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    ANTHROPIC_API_KEY: str = ""        # Set via env: ANTHROPIC_API_KEY
    ANTHROPIC_MODEL: str = "claude-3-5-haiku-20241022"

    # ── Authentication ────────────────────────────────────────────────────────
    ENABLE_AUTH: bool = False          # Set True in production
    JWT_SECRET: str = "aegisops-super-secret-change-in-production-32chars!"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60

    # ── Jaeger Distributed Tracing ────────────────────────────────────────────
    JAEGER_ENABLED: bool = False       # Set True when Jaeger sidecar is running
    JAEGER_OTLP_ENDPOINT: str = "http://jaeger:4317"

    model_config = {"env_file": "configs/default.env", "extra": "ignore"}

settings = Settings()
