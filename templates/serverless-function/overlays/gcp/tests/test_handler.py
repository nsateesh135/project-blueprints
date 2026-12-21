from pathlib import Path

from functions_framework import create_app

SOURCE = str(Path(__file__).parents[1] / "functions" / "{{project_slug}}" / "main.py")


def client():
    return create_app("handler", SOURCE).test_client()


def test_pubsub_push_is_processed(load_event):
    resp = client().post("/", json=load_event("pubsub.json"))
    assert resp.status_code == 200
    assert resp.get_json()["event_id"] == "1234567890"


def test_non_pubsub_body_is_rejected():
    assert client().post("/", json={"hello": "world"}).status_code == 400
