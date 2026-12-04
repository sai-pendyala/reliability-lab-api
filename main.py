from fastapi import FastAPI, HTTPException, Response, status, Query

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from typing import Annotated, Literal

from uuid import UUID, uuid4

from datetime import datetime, timezone

app = FastAPI()


class AccountCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=100)
    currency: Literal["INR"]

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Name must not be blank")
        return value


class TransferCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_account_id: UUID
    destination_account_id: UUID
    amount: int = Field(gt=0, le=9_223_372_036_854_775_807, strict=True)

    @model_validator(mode="after")
    def validate_different_accounts(self):
        if self.source_account_id == self.destination_account_id:
            raise ValueError("Source and destination accounts must be different")
        return self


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

entries = [
    {
        "id": "850e8400-e29b-41d4-a716-446655440005",
        "account_id": "4ed95672-87e5-4363-a07b-9a36757b5052",
        "transfer_id": "750e8400-e29b-41d4-a716-446655440005",
        "entry_type": "CREDIT",
        "amount_minor": 150000,
        "currency": "INR",
        "created_at": "2026-12-02T10:00:00Z",
    },
    {
        "id": "850e8400-e29b-41d4-a716-446655440002",
        "account_id": "4ed95672-87e5-4363-a07b-9a36757b5052",
        "transfer_id": "750e8400-e29b-41d4-a716-446655440002",
        "entry_type": "DEBIT",
        "amount_minor": 200000,
        "currency": "INR",
        "created_at": "2026-12-02T12:00:00Z",
    },
    {
        "id": "850e8400-e29b-41d4-a716-446655440004",
        "account_id": "4ed95672-87e5-4363-a07b-9a36757b5052",
        "transfer_id": "750e8400-e29b-41d4-a716-446655440004",
        "entry_type": "CREDIT",
        "amount_minor": 300000,
        "currency": "INR",
        "created_at": "2026-12-02T11:00:00Z",
    },
    {
        "id": "850e8400-e29b-41d4-a716-446655440006",
        "account_id": "cc220bed-845b-49f2-8f94-f3f2a8fc1c5b",
        "transfer_id": "750e8400-e29b-41d4-a716-446655440006",
        "entry_type": "CREDIT",
        "amount_minor": 100000,
        "currency": "INR",
        "created_at": "2026-12-01T15:00:00Z",
    },
    {
        "id": "850e8400-e29b-41d4-a716-446655440003",
        "account_id": "4ed95672-87e5-4363-a07b-9a36757b5052",
        "transfer_id": "750e8400-e29b-41d4-a716-446655440003",
        "entry_type": "DEBIT",
        "amount_minor": 50000,
        "currency": "INR",
        "created_at": "2026-12-02T11:00:00Z",
    },
    {
        "id": "850e8400-e29b-41d4-a716-446655440001",
        "account_id": "4ed95672-87e5-4363-a07b-9a36757b5052",
        "transfer_id": "750e8400-e29b-41d4-a716-446655440001",
        "entry_type": "CREDIT",
        "amount_minor": 100000,
        "currency": "INR",
        "created_at": "2026-12-02T09:00:00Z",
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
    return {"items": accounts}


@app.get("/accounts/{account_id}")
def get_account(account_id: UUID):
    for account in accounts:
        if account["id"] == str(account_id):
            return account
    else:
        raise HTTPException(status_code=404, detail="Account not found")


@app.get("/accounts/{account_id}/entries")
def get_entries(
    account_id: UUID,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    for account in accounts:
        if account["id"] == str(account_id):
            account_entries = [
                entry for entry in entries if entry["account_id"] == str(account_id)
            ]
            sorted_account_entries = sorted(
                account_entries,
                key=lambda entry: (entry["created_at"], entry["id"]),
                reverse=True,
            )
            total = len(sorted_account_entries)
            page_entries = sorted_account_entries[offset : offset + limit]
            return {
                "items": page_entries,
                "limit": limit,
                "offset": offset,
                "total": total,
            }
    else:
        raise HTTPException(status_code=404, detail="Account not found")


@app.post("/accounts", status_code=status.HTTP_201_CREATED)
def create_account(account_data: AccountCreate, response: Response):
    new_account = {
        "id": str(uuid4()),
        "name": account_data.name,
        "currency": account_data.currency,
        "balance_minor": 0,
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00.00", "Z"),
    }

    accounts.append(new_account)
    response.headers["Location"] = f"/accounts/{new_account['id']}"

    return new_account
