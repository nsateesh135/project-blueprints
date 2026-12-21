"""All configuration comes from environment variables, so the same code runs in every environment."""

import datetime as dt
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    env: str
    source_url: str
    target_table: str
    run_date: dt.date
    log_level: str = "INFO"


def load_settings() -> Settings:
    run_date = os.getenv("RUN_DATE") or (dt.date.today() - dt.timedelta(days=1)).isoformat()
    return Settings(
        env=os.getenv("ENV", "dev"),
        source_url=os.environ["SOURCE_URL"],
        target_table=os.environ["TARGET_TABLE"],
        run_date=dt.date.fromisoformat(run_date),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )
