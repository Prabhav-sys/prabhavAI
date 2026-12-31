from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Enterprise Editorial AI"
    app_env: Literal["development", "test", "production"] = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:3000"
    dashboard_url: str = "http://localhost:3000"

    database_url: str = "sqlite+aiosqlite:///./data/editorial.db"

    scheduler_enabled: bool = False
    cron_schedule: str = "0 7 * * *"
    timezone: str = "Asia/Kolkata"
    topic_lookback_hours: int = 48
    top_n_topics: int = 5
    max_rewrite_loops: int = 2

    email_enabled: bool = False
    recipient_email: str = "prabhatpaswan028@gmail.com"
    resend_api_key: SecretStr = SecretStr("")
    email_from: str = "Editorial AI <onboarding@resend.dev>"

    llm_provider: Literal["groq", "openai", "anthropic", "gemini"] = "groq"
    groq_api_key: SecretStr = SecretStr("")
    groq_base_url: str = "https://api.groq.com/openai/v1"
    llm_model: str = "openai/gpt-oss-120b"
    openai_api_key: SecretStr = SecretStr("")
    openai_base_url: str = "https://api.openai.com/v1"
    anthropic_api_key: SecretStr = SecretStr("")
    gemini_api_key: SecretStr = SecretStr("")

    tavily_api_key: SecretStr = SecretStr("")
    serper_api_key: SecretStr = SecretStr("")
    perplexity_api_key: SecretStr = SecretStr("")
    firecrawl_api_key: SecretStr = SecretStr("")
    reddit_user_agent: str = "enterprise-editorial-ai/0.1"

    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: SecretStr = SecretStr("")
    qdrant_collection: str = "editorial_memory"
    embedding_provider: Literal["fastembed", "openai"] = "fastembed"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dimension: int = 384
    deduplication_threshold: float = 0.88

    whisper_model: str = "whisper-1"
    tts_model: str = "tts-1"

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
