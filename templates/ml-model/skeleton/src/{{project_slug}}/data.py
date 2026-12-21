"""Data loading. Swap the CSV reader for your warehouse snapshot query — keep the signature."""

import csv
from pathlib import Path


def load_rows(path: str | Path) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))
