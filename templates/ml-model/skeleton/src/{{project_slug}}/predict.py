"""Batch prediction: python -m {{project_slug}}.predict configs/params.yaml"""

import csv
import sys
from pathlib import Path

import joblib

from .config import load_params
from .data import load_rows
from .features import split_xy, to_matrix


def predict_rows(model, rows: list[dict], params: dict) -> list[float]:
    target = params["data"]["target"]
    X = [{k: v for k, v in r.items() if k != target} for r in rows]
    return [float(p) for p in model.predict_proba(to_matrix(X, params))[:, 1]]


def main(params: dict) -> None:
    model = joblib.load(params["paths"]["model"])
    rows = load_rows(params["data"]["predict_path"])
    scores = predict_rows(model, rows, params)
    out = Path(params["paths"]["predictions"])
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "score"])
        w.writerows(enumerate(scores))
    print(f"wrote {len(scores)} predictions to {out}")


__all__ = ["predict_rows", "split_xy"]

if __name__ == "__main__":
    main(load_params(sys.argv[1] if len(sys.argv) > 1 else "configs/params.yaml"))
