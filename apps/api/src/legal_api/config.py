"""API configuration loaded from environment (see .env.example)."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    api_env: str = "development"
    api_log_level: str = "info"
    legal_disclaimer: str = (
        "This is a research tool, not legal advice. Verify all authorities independently."
    )

    database_url: str = "postgresql+psycopg://legal:legal@localhost:5432/legal"
    opensearch_url: str = "http://localhost:9200"
    redis_url: str = "redis://localhost:6379/0"

    default_search_limit: int = 20
    max_search_limit: int = 100


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
