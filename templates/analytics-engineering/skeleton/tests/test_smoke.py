"""Fast project-structure checks — no warehouse needed. Runs in CI before dbt."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
PREFIXES = {"staging": ("stg_",), "intermediate": ("int_",), "marts": ("fct_", "dim_", "mart_", "rpt_")}
HARDCODED = re.compile(r"\b(from|join)\s+`?[\w-]+\.[\w-]+\.[\w-]+`?", re.IGNORECASE)


def _models() -> list[Path]:
    return sorted(MODELS.rglob("*.sql"))


def _documented() -> set[str]:
    names: set[str] = set()
    for yml in MODELS.rglob("*.yml"):
        names |= set(re.findall(r"^\s*-\s*name:\s*(\w+)", yml.read_text(), re.MULTILINE))
    return names


def test_models_follow_layer_naming():
    bad = []
    for sql in _models():
        prefixes = PREFIXES.get(sql.relative_to(MODELS).parts[0])
        if prefixes and not sql.stem.startswith(prefixes):
            bad.append(f"{sql.relative_to(ROOT)} (expected {'/'.join(prefixes)})")
    assert not bad, f"rename: {bad}"


def test_every_model_is_documented():
    documented = _documented()
    missing = [s.stem for s in _models() if s.stem not in documented]
    assert not missing, f"add these models to a .yml with a description: {missing}"


def test_no_hardcoded_relations():
    offenders = [str(s.relative_to(ROOT)) for s in _models() if HARDCODED.search(s.read_text())]
    assert not offenders, f"use ref()/source() instead of hard-coded tables: {offenders}"
