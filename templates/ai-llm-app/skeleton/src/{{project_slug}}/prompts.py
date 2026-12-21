"""Load versioned prompt files from prompts/."""

from functools import cache
from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"


@cache
def load_prompt(name: str, version: str) -> str:
    return (PROMPTS_DIR / f"{name}.{version}.md").read_text()
