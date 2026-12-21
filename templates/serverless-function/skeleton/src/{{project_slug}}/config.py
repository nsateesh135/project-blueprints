import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    env: str
    target: str
    log_level: str


def load_settings() -> Settings:
    return Settings(
        env=os.getenv("ENV", "dev"),
        target=os.getenv("TARGET", ""),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )
