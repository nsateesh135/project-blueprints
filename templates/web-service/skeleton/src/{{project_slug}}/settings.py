"""Settings come from environment variables only; secrets are injected by the platform in staging/prod."""

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    env: str
    database_url: str
    log_level: str
    api_key: str | None


@lru_cache
def get_settings() -> Settings:
    return Settings(
        env=os.getenv("ENV", "dev"),
        database_url=os.getenv("DATABASE_URL", "postgresql+psycopg://app:app@localhost:5432/app"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        api_key=os.getenv("API_KEY") or None,
    )
