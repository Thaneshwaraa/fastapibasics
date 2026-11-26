import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.dependencies.common import get_db
from app.main import app
from app.models import game, user  # noqa: F401  (register models)


@pytest.fixture()
def client():
    """TestClient backed by a fresh in-memory SQLite DB per test."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()


def register(client, username="alice", password="password123"):
    r = client.post("/auth/register", json={"username": username, "password": password})
    assert r.status_code == 201, r.text
    return r.json()


@pytest.fixture()
def auth_headers(client):
    tokens = register(client)
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest.fixture()
def other_headers(client):
    tokens = register(client, "bob", "password123")
    return {"Authorization": f"Bearer {tokens['access_token']}"}


GAME = {"title": "Hades", "genre": "Roguelike", "platform": "PC"}
