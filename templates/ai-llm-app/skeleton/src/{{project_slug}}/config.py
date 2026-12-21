"""All configuration from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    env: str = os.getenv("ENV", "dev")
    model: str = os.getenv("LLM_MODEL", "claude-opus-5-5")
    effort: str = os.getenv("LLM_EFFORT", "medium")
    max_tokens: int = int(os.getenv("LLM_MAX_TOKENS", "16000"))
    prompt_version: str = os.getenv("PROMPT_VERSION", "v1")
    max_input_chars: int = int(os.getenv("MAX_INPUT_CHARS", "8000"))
    max_cost_usd_per_day: float = float(os.getenv("MAX_COST_USD_PER_DAY", "5"))


settings = Settings()
