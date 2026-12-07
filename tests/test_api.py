NEW_EXPENSE = {
    "amount": 250.75,
    "category": "shopping",
    "note": "Notebook and pens",
    "date": "2026-12-04",
}


def test_health_check_is_public(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_expenses_require_login(client):
    response = client.get("/expenses")
    assert response.status_code == 401


def test_register_then_duplicate_is_rejected(client):
    body = {"username": "demo", "password": "demo-pass-1234"}
    assert client.post("/register", json=body).status_code == 201
    assert client.post("/register", json=body).status_code == 409


def test_login_with_wrong_password_fails(client):
    client.post("/register", json={"username": "demo", "password": "demo-pass-1234"})
    response = client.post("/login", data={"username": "demo", "password": "wrong-password"})
    assert response.status_code == 401


def test_login_returns_token(client):
    client.post("/register", json={"username": "demo", "password": "demo-pass-1234"})
    response = client.post("/login", data={"username": "demo", "password": "demo-pass-1234"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert len(response.json()["access_token"]) > 20


def test_list_expenses_when_logged_in(client, auth_headers):
    response = client.get("/expenses", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_create_expense(client, auth_headers):
    response = client.post("/expenses", json=NEW_EXPENSE, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["id"] == 4
    listing = client.get("/expenses", headers=auth_headers).json()
    assert len(listing) == 4


def test_create_expense_rejects_bad_data(client, auth_headers):
    bad = {"amount": -5, "category": "games", "note": "", "date": "tomorrow"}
    response = client.post("/expenses", json=bad, headers=auth_headers)
    assert response.status_code == 422
    bad_fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert bad_fields == {"amount", "category", "date"}


def test_replace_expense(client, auth_headers):
    updated = {**NEW_EXPENSE, "amount": 300.0}
    response = client.put("/expenses/1", json=updated, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["amount"] == 300.0


def test_delete_expense(client, auth_headers):
    assert client.delete("/expenses/2", headers=auth_headers).status_code == 204
    assert client.get("/expenses/2", headers=auth_headers).status_code == 404