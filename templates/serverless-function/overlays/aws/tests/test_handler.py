import importlib.util
from pathlib import Path

SOURCE = Path(__file__).parents[1] / "functions" / "{{project_slug}}" / "main.py"


def load_handler():
    spec = importlib.util.spec_from_file_location("fn_main", SOURCE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.handler


def test_eventbridge_event(load_event):
    [result] = load_handler()(load_event("eventbridge.json"), None)
    assert result["status"] == "ok"


def test_s3_event(load_event):
    [result] = load_handler()(load_event("s3.json"), None)
    assert result["input"]["bucket"] == "my-landing-bucket"
