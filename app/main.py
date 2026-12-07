import datetime
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app.auth import (
    USERS,
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)

app = FastAPI(title="Pocket Ledger", version="0.3.0")
protected = [Depends(get_current_user)]
Category = Literal["food", "transport", "bills", "shopping", "health", "other"]

class ExpenseIn(BaseModel):
    """What a client send when creating or replacing an expense."""

    amount: float = Field(gt=0, description="Amount in PHP, must be above 0")
    category: Category
    note: str = Field(default="", max_length=200)
    date: datetime.date

class Expense(ExpenseIn):
    """What the API returns: the same fields plus the id the server chose."""

    id: int

class UserIn(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8, max_length=100)

class Token(BaseModel):
    access_token: str
    token_type: str

# Temporary in-memory storage.

EXPENSES: list[Expense] = [
    Expense(id=1, amount=120.50, category="food", note="Lunch", date="2026-12-01"),
    Expense(id=2, amount=45.00, category="transport", note="Tricycle", date="2026-12-01"),
    Expense(id=3, amount=899.00, category="bills", note="Internet", date="2026-12-02"),
]

def find_index(expense_id: int) -> int:
    for index, expense in enumerate(EXPENSES):
        if expense.id == expense_id:
            return index
    raise HTTPException(status_code=404, detail="Expense not found")

def next_id() -> int:
    return max((e.id for e in EXPENSES), default=0) + 1

@app.get("/")
def read_root():
    return {"status": "ok", "app": "Pocket Ledger"}

@app.post("/register", status_code=201)
def register(user: UserIn):
    if user.username in USERS:
        raise HTTPException(status_code=409, detail="Username already taken")
    USERS[user.username] = hash_password(user.password)
    return {"username": user.username}

@app.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends()):
    hashed = USERS.get(form.username)
    if hashed is None or not verify_password(form.password, hashed):
        raise HTTPException(
            status_code=401,
            detail="Wrong username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(form.username), token_type="bearer")

@app.get("/expenses", response_model=list[Expense], dependencies=protected)
def list_expenses():
    return EXPENSES

@app.get("/expenses/{expense_id}", response_model=Expense, dependencies=protected)
def list_expenses(expense_id: int):
    return EXPENSES[find_index(expense_id)]

@app.post("/expenses", response_model=Expense, status_code=201, dependencies=protected)
def create_expense(payload: ExpenseIn):
    expense = Expense(id=next_id(), **payload.model_dump())
    EXPENSES.append(expense)
    return expense

@app.put("/expenses/{expense_id}", response_model=Expense, dependencies=protected)
def replace_expense(expense_id: int, payload: ExpenseIn):
    index = find_index(expense_id)
    updated = Expense(id=expense_id, **payload.model_dump())
    EXPENSES[index] = updated
    return updated

@app.delete("/expenses/{expense_id}", status_code=204, dependencies=protected)
def delete_expense(expense_id: int):
    EXPENSES.pop(find_index(expense_id))
