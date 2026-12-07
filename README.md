# Pocket Ledger

A small expense-tracking REST API buildt with FastAPI, log in with a JWT, then add, list, update and delete expenses.

## Features

- Regitster and log in (JWT access tokens, Argon2 password hashing)
- Create, read, update, and delete expenses (all routes protected)
- Input validation: amount above 0, fixed categories, real dates
- Interactive API docs at `/docs`
- Automated tests with pytest

## Tech

Python 3.11, FastAPI, Pydantic, PyJWT, pwdlib (Argon2), pytest

##

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Then start the server:

```powershell
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API.