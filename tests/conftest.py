import os

# Must be set BEFORE the app is imported.
os.environ.setdefault("SECRET_KEY", "test-secret-key-only-used-by-pytest-0123456789")
os.environ.setdefault("DATABASE_URL", "sqlite://")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    """A test client wired to a brand-new, empty, in-memory database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def make_headers(client):
    """Returns a function that registers + logs in a user and gives back the auth header."""

    def _make(username: str) -> dict:
        password = "test-pass-1234"
        client.post("/register", json={"username": username, "password": password})
        response = client.post("/login", data={"username": username, "password": password})
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _make


@pytest.fixture
def auth_headers(make_headers):
    return make_headers("tester")