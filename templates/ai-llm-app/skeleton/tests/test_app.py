from fastapi.testclient import TestClient

from {{project_slug}}.app import app, get_llm


def test_ask_returns_answer(llm):
    app.dependency_overrides[get_llm] = lambda: llm
    client = TestClient(app)
    r = client.post("/ask", json={"question": "what is in the docs?"})
    assert r.status_code == 200
    assert r.json()["answer"].startswith("ok")
    assert client.post("/ask", json={"question": ""}).status_code == 400
    app.dependency_overrides.clear()
