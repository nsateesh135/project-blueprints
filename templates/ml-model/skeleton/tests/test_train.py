import copy

from {{project_slug}}.config import load_params
from {{project_slug}}.evaluate import check_thresholds
from {{project_slug}}.train import train


def test_train_on_sample_beats_thresholds(tmp_path):
    params = copy.deepcopy(load_params("configs/params.yaml"))
    params["paths"] = {k: str(tmp_path / v) for k, v in params["paths"].items()}
    metrics = train(params)
    assert check_thresholds(metrics, params["thresholds"]) == []


def test_threshold_check_reports_failures():
    assert check_thresholds({"roc_auc": 0.5}, {"min_roc_auc": 0.7}) == ["roc_auc=0.5 < 0.7"]
