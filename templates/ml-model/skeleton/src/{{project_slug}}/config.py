"""Load a run config (configs/params.yaml)."""

from pathlib import Path

import yaml


def load_params(path: str | Path = "configs/params.yaml") -> dict:
    return yaml.safe_load(Path(path).read_text())
