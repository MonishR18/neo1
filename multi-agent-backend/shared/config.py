"""Central configuration for all microservices."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Multi-Agent AI Research Assistant"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False

    # PostgreSQL
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/maara"
    )
    database_pool_size: int = 20
    database_max_overflow: int = 10

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # NATS (event bus)
    nats_url: str = "nats://localhost:4222"
    nats_stream: str = "MAARA_EVENTS"
    nats_replay_window_hours: int = 72

    # Auth
    jwt_secret: SecretStr = SecretStr("change-me-in-production-use-256-bit-key")
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    jwt_refresh_expire_days: int = 7

    # AI providers
    openai_api_key: SecretStr | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    gemini_api_key: SecretStr | None = None
    ollama_base_url: str = "http://localhost:11434"
    vllm_base_url: str = "http://localhost:8000/v1"
    default_llm_provider: Literal["openai", "gemini", "ollama", "vllm"] = "openai"
    default_embedding_model: str = "text-embedding-3-small"

    # Service URLs (internal mesh)
    api_gateway_url: str = "http://localhost:8080"
    orchestrator_url: str = "http://localhost:8081"
    workflow_engine_url: str = "http://localhost:8082"
    memory_engine_url: str = "http://localhost:8083"
    rag_engine_url: str = "http://localhost:8084"
    vector_engine_url: str = "http://localhost:8085"
    realtime_engine_url: str = "http://localhost:8086"
    tool_executor_url: str = "http://localhost:8087"
    auth_service_url: str = "http://localhost:8088"
    observability_url: str = "http://localhost:8089"

    # Tool execution sandbox
    sandbox_enabled: bool = True
    sandbox_timeout_seconds: int = 120
    sandbox_max_memory_mb: int = 512
    sandbox_allowed_commands: list[str] = Field(
        default_factory=lambda: ["python", "pip", "curl", "wget"]
    )

    # Rate limiting
    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 60

    # Observability
    otel_exporter_endpoint: str = "http://localhost:4317"
    otel_service_name: str = "maara"
    prometheus_port: int = 9090
    log_level: str = "INFO"

    # RAG
    chunk_size: int = 512
    chunk_overlap: int = 64
    rag_top_k: int = 8
    upload_dir: str = "./data/uploads"

    # Reflection
    reflection_max_iterations: int = 3
    reflection_quality_threshold: float = 0.75


@lru_cache
def get_settings() -> Settings:
    return Settings()
