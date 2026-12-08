import datetime
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models
from app.auth import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from app.database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create any missing tables.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Pocket Ledger", version="0.4.0", lifespan=lifespan)

Category = Literal["food", "transport", "bills", "shopping", "health", "other"]


class ExpenseIn(BaseModel):
    """What a client sends when creating or replacing an expense."""

    amount: float = Field(gt=0, description="Amount in PHP, must be above 0")
    category: Category
    note: str = Field(default="", max_length=200)
    date: datetime.date


class Expense(ExpenseIn):
    """What the API returns: the same fields plus the id the server chose."""

    model_config = ConfigDict(from_attributes=True)

    id: int


class UserIn(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8, max_length=100)


class Token(BaseModel):
    access_token: str
    token_type: str

class CategoryTotal(BaseModel):
    category: str
    items: int
    total: float


class MonthlySummary(BaseModel):
    month: str
    items: int
    total: float
    by_category: list[CategoryTotal]


def get_own_expense(db: Session, expense_id: int, user: models.User) -> models.Expense:
    expense = db.scalar(
        select(models.Expense).where(
            models.Expense.id == expense_id,
            models.Expense.user_id == user.id,
        )
    )
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.get("/")
def read_root():
    return {"status": "ok", "app": "Pocket Ledger"}


@app.post("/register", status_code=201)
def register(user: UserIn, db: Session = Depends(get_db)):
    existing = db.scalar(select(models.User).where(models.User.username == user.username))
    if existing is not None:
        raise HTTPException(status_code=409, detail="Username already taken")
    db.add(models.User(username=user.username, password_hash=hash_password(user.password)))
    db.commit()
    return {"username": user.username}


@app.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(models.User).where(models.User.username == form.username))
    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Wrong username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=create_access_token(user.username), token_type="bearer")


@app.get("/expenses", response_model=list[Expense])
def list_expenses(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = (
        select(models.Expense)
        .where(models.Expense.user_id == current_user.id)
        .order_by(models.Expense.id)
    )
    return db.scalars(query).all()


@app.get("/expenses/{expense_id}", response_model=Expense)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_own_expense(db, expense_id, current_user)


@app.post("/expenses", response_model=Expense, status_code=201)
def create_expense(
    payload: ExpenseIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    expense = models.Expense(user_id=current_user.id, **payload.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@app.put("/expenses/{expense_id}", response_model=Expense)
def replace_expense(
    expense_id: int,
    payload: ExpenseIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    expense = get_own_expense(db, expense_id, current_user)
    for field, value in payload.model_dump().items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    expense = get_own_expense(db, expense_id, current_user)
    db.delete(expense)
    db.commit()

@app.get("/summary", response_model=MonthlySummary)
def monthly_summary(
    month: str = Query(pattern=r"^20\d{2}-(0[1-9]|1[0-2])$", description="Month like 2026-12"),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    year, month_number = (int(part) for part in month.split("-"))
    start = datetime.date(year, month_number, 1)
    if month_number == 12:
        end = datetime.date(year + 1, 1, 1)
    else:
        end = datetime.date(year, month_number + 1, 1)

    total = func.sum(models.Expense.amount)
    query = (
        select(models.Expense.category, func.count(models.Expense.id), total)
        .where(
            models.Expense.user_id == current_user.id,
            models.Expense.date >= start,
            models.Expense.date < end,
        )
        .group_by(models.Expense.category)
        .order_by(total.desc())
    )
    rows = db.execute(query).all()

    by_category = [
        CategoryTotal(category=category, items=items, total=float(amount))
        for category, items, amount in rows
    ]
    return MonthlySummary(
        month=month,
        items=sum(row.items for row in by_category),
        total=round(sum(row.total for row in by_category), 2),
        by_category=by_category,
    )