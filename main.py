from fastapi import FastAPI
from fastapi import HTTPException

from uuid import UUID

app = FastAPI()

accounts = [
    {
        "id": "4ed95672-87e5-4363-a07b-9a36757b5052",
        "name": "Sai",
        "currency": "INR",
        "balance_minor": 1000000,
    },
    {
        "id": "cc220bed-845b-49f2-8f94-f3f2a8fc1c5b",
        "name": "Savings",
        "currency": "INR",
        "balance_minor": 500000,
    },
    {
        "id": "40c6d509-36ce-4ad4-917d-95d425c4e76d",
        "name": "Emergency Fund",
        "currency": "INR",
        "balance_minor": 250000,
    },
]


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}


@app.get("/healthz")
def check_health():
    return {"status": "ok"}


@app.get("/about")
def read_about():
    return {
        "service": "Reliability Lab API",
        "description": "A simulated double-entry ledger API for learning backend and SRE practices.",
    }

@app.get("/accounts")
def get_accounts():
    return {
        "items": accounts
    }

@app.get("/accounts/{account_id}")
def get_account(account_id: UUID):
    for account in accounts:
        if account["id"] == str(account_id):
            return account
    else:
        raise HTTPException(status_code=404, detail="Account not found")

