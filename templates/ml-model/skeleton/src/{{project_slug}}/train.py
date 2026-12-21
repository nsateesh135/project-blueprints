"""python -m {{project_slug}}.train configs/params.yaml"""

import json
import sys
from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from . import tracking
from .config import load_params
from .data import load_rows
from .evaluate import compute_metrics
from .features import build_preprocessor, split_xy, to_matrix


def build_model(params: dict) -> Pipeline:
    clf = LogisticRegression(random_state=params["seed"], **params["model"]["params"])
    return Pipeline([("prep", build_preprocessor(params)), ("clf", clf)])


def train(params: dict) -> dict:
    rows = load_rows(params["data"]["train_path"])
    X, y = split_xy(rows, params)
    X_tr, X_te, y_tr, y_te = train_test_split(
        to_matrix(X, params),
        y,
        test_size=params["data"]["test_size"],
        random_state=params["seed"],
        stratify=y,
    )
    with tracking.run(params):
        model = build_model(params).fit(X_tr, y_tr)
        metrics = compute_metrics(model, X_te, y_te)
        tracking.log_metrics(metrics)
        paths = params["paths"]
        Path(paths["model"]).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(model, paths["model"])
        Path(paths["metrics"]).parent.mkdir(parents=True, exist_ok=True)
        Path(paths["metrics"]).write_text(json.dumps(metrics, indent=2))
        tracking.register(paths["model"], "{{project_slug}}")
    return metrics


if __name__ == "__main__":
    print(
        json.dumps(train(load_params(sys.argv[1] if len(sys.argv) > 1 else "configs/params.yaml")), indent=2)
    )
