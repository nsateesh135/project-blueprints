def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_ready_checks_db(client):
    assert client.get("/ready").status_code == 200


def test_create_and_get_item(client):
    created = client.post("/items", json={"title": "first"})
    assert created.status_code == 201
    item_id = created.json()["id"]
    assert client.get(f"/items/{item_id}").json()["title"] == "first"
    assert len(client.get("/items").json()) == 1


def test_missing_item_is_404(client):
    assert client.get("/items/999").status_code == 404


def test_validation_error(client):
    assert client.post("/items", json={"title": ""}).status_code == 422


def test_requires_api_key(client):
    assert client.get("/items", headers={"X-API-Key": "wrong"}).status_code == 401
