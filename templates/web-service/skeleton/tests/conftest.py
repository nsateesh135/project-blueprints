import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from {{project_slug}}.db import Base, get_session
from {{project_slug}}.main import create_app
from {{project_slug}}.settings import get_settings


@pytest.fixture
def client(monkeypatch):
    """App wired to an in-memory SQLite DB — no Postgres or network needed."""
    monkeypatch.setenv("API_KEY", "test-key")
    get_settings.cache_clear()
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, expire_on_commit=False)

    def override():
        with TestSession() as s:
            yield s

    app = create_app()
    app.dependency_overrides[get_session] = override
    with TestClient(app, headers={"X-API-Key": "test-key"}) as c:
        yield c
    get_settings.cache_clear()
