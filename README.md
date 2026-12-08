# Pocket Ledger

![CI](https://github.com/nadiateh/pocket-ledger/actions/workflows/ci.yml/badge.svg)

A small expense-tracking REST API buildt with FastAPI and PostgreSql. Register, log in with a JWT, then add, list, update and delete your own expenses and see monthly totals per category.

## Features

- Regitster and log in (JWT access tokens, Argon2 password hashing)
- Create, read, update, and delete expenses; each user only sees their own
- Monthly summary: total and per-category spending for any month
- Input validation: amount above 0, fixed categories, real dates
- PostreSQL storage with SQLAlchemy; the whole stck runs with Docker Compose
- Interactive API docs at `/docs`
- Automated tests with pytest

## Tech

Python 3.11, FastAPI, Pydantic, SQLAlchemy, PostgreSQL, PyJWT, pwdlib (Argon2), Docker Compose, pytest

## Run it with Docker (recommended)

```powershell
git clone https://github.com/nadiateh/pocket-ledger.git
cd pocket-ledger
copy .env.example .env
```

Open `.env` and fill in the values:

- `SECRET_KEY`: a long random string
- `POSTGRES_PASSWORD`: a random password
- `DATABASE_URL`: the same password inside the address (used when running outside Docker)

You can generate random values with:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Then start everything:

```powershell
docker compose up -d --build
```

Open http://127.0.0.1:8001/docs to try the API.

## Run the API on your machine instead

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
docker compose up -d db
uvicorn app.main:app --reload
```

The docs are then at http://127.0.0.1:8000/docs.

## Run the tests

```powershell
pytest -v
```