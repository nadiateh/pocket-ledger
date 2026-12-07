import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-only-used-by-pytest-0123456789")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import auth, main  # noqa: E402


@pytest.fixture(autouse=True)
def clean_state():
    """Give every test a fresh app: no users, original sample expenses."""
    original = list(main.EXPENSES)
    auth.USERS.clear()
    yield
    main.EXPENSES[:] = original
    auth.USERS.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


@pytest.fixture
def auth_headers(client):
    """Register and log in a test user, return the Authorization header."""
    client.post("/register", json={"username": "tester", "password": "test-pass-1234"})
    response = client.post("/login", data={"username": "tester", "password": "test-pass-1234"})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}