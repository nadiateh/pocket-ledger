NEW_EXPENSE = {
    "amount": 250.75,
    "category": "shopping",
    "note": "Notebook and pens",
    "date": "2026-12-04",
}


def add_expense(client, headers, **overrides):
    """Create an expense through the API and return its JSON."""
    response = client.post("/expenses", json={**NEW_EXPENSE, **overrides}, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_health_check_is_public(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "broken"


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


def test_new_user_starts_with_no_expenses(client, auth_headers):
    response = client.get("/expenses", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


def test_create_expense(client, auth_headers):
    response = client.post("/expenses", json=NEW_EXPENSE, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["amount"] == 250.75
    assert len(client.get("/expenses", headers=auth_headers).json()) == 1


def test_create_expense_rejects_bad_data(client, auth_headers):
    bad = {"amount": -5, "category": "games", "note": "", "date": "tomorrow"}
    response = client.post("/expenses", json=bad, headers=auth_headers)
    assert response.status_code == 422
    bad_fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert bad_fields == {"amount", "category", "date"}


def test_replace_expense(client, auth_headers):
    created = add_expense(client, auth_headers)
    updated = {**NEW_EXPENSE, "amount": 300.0}
    response = client.put(f"/expenses/{created['id']}", json=updated, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["amount"] == 300.0


def test_delete_expense(client, auth_headers):
    created = add_expense(client, auth_headers)
    assert client.delete(f"/expenses/{created['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/expenses/{created['id']}", headers=auth_headers).status_code == 404


def test_users_cannot_see_each_others_expenses(client, make_headers):
    alice = make_headers("alice")
    bobby = make_headers("bobby")
    created = add_expense(client, alice)
    assert client.get("/expenses", headers=bobby).json() == []
    assert client.get(f"/expenses/{created['id']}", headers=bobby).status_code == 404
    assert client.delete(f"/expenses/{created['id']}", headers=bobby).status_code == 404
    assert client.get(f"/expenses/{created['id']}", headers=alice).status_code == 200


def test_monthly_summary_groups_by_category(client, auth_headers):
    add_expense(client, auth_headers, amount=100, category="food", date="2026-12-01")
    add_expense(client, auth_headers, amount=50, category="food", date="2026-12-15")
    add_expense(client, auth_headers, amount=200, category="bills", date="2026-12-31")
    add_expense(client, auth_headers, amount=999, category="food", date="2026-11-30")
    response = client.get("/summary", params={"month": "2026-12"}, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == 3
    assert data["total"] == 350.0
    assert [row["category"] for row in data["by_category"]] == ["bills", "food"]
    assert data["by_category"][1]["total"] == 150.0


def test_summary_rejects_bad_month(client, auth_headers):
    response = client.get("/summary", params={"month": "2026-13"}, headers=auth_headers)
    assert response.status_code == 422