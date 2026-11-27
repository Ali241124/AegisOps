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

    class Config:
        env_file = "configs/default.env"
        extra = "ignore"

settings = Settings()
