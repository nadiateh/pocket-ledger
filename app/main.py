from fastapi import FastAPI, HTTPException

app = FastAPI(title="Pocket Ledger", version="0.1.0")

# Temporary fake data

EXPENSES = [
    {"id": 1, "amount": 120.50, "category": "food", "note": "Lunch", "date": "2026-12-01"},
    {"id": 2, "amount": 45.00, "category": "transport", "note": "Tricycle", "date": "2026-12-01"},
    {"id": 3, "amount": 899.00, "category": "bills", "note": "Internet", "date": "2026-12-02"},
]

@app.get("/")
def read_root():
    return {"status": "ok", "app": "Pocket Ledger"}

@app.get("/expenses")
def list_expenses():
    return EXPENSES

@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    for expense in EXPENSES:
        if expense["id"] == expense_id:
            return expense
    raise HTTPException(status_code=404, detail="Expense not found")