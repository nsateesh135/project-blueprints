"""python -m {{project_slug}}.evaluate configs/params.yaml — exits 1 if metrics are below thresholds."""

import json
import sys
from pathlib import Path

from sklearn.metrics import accuracy_score, roc_auc_score

from .config import load_params


def compute_metrics(model, X, y) -> dict:
    proba = model.predict_proba(X)[:, 1]
    return {
        "roc_auc": round(float(roc_auc_score(y, proba)), 4),
        "accuracy": round(float(accuracy_score(y, model.predict(X))), 4),
    }


def check_thresholds(metrics: dict, thresholds: dict) -> list[str]:
    failures = []
    for key, minimum in thresholds.items():
        name = key.removeprefix("min_")
        if metrics.get(name, float("-inf")) < minimum:
            failures.append(f"{name}={metrics.get(name)} < {minimum}")
    return failures


def main(params: dict) -> int:
    metrics = json.loads(Path(params["paths"]["metrics"]).read_text())
    failures = check_thresholds(metrics, params["thresholds"])
    print(json.dumps(metrics), "FAIL: " + "; ".join(failures) if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(load_params(sys.argv[1] if len(sys.argv) > 1 else "configs/params.yaml")))
