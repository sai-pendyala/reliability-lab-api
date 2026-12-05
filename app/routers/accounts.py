from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, HTTPException, Query, Response, status

from app.schemas import (
    AccountCreate,
    AccountRead,
    AccountListRead,
    LedgerEntryPageRead,
    ProblemDetails,
)
from app.store import accounts, entries

router = APIRouter()


def problem_response(description: str):
    return {
        "description": description,
        "content": {
            "application/problem+json": {"schema": ProblemDetails.model_json_schema()}
        },
    }


@router.get("/accounts", response_model=AccountListRead)
def get_accounts():
    return {"items": accounts}


@router.get(
    "/accounts/{account_id}",
    response_model=AccountRead,
    responses={
        404: problem_response("Account not found"),
        422: problem_response("Path parameter validation failed"),
    },
)
def get_account(account_id: UUID):
    for account in accounts:
        if account["id"] == str(account_id):
            return account
    else:
        raise HTTPException(status_code=404, detail="Account not found")


@router.get(
    "/accounts/{account_id}/entries",
    response_model=LedgerEntryPageRead,
    responses={
        404: problem_response("Account not found"),
        422: problem_response("Path or query parameter validation failed"),
    },
)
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


@router.post(
    "/accounts",
    status_code=status.HTTP_201_CREATED,
    response_model=AccountRead,
    responses={
        400: problem_response("Malformed JSON"),
        422: problem_response("Request validation failed"),
    },
)
def create_account(account_data: AccountCreate, response: Response):
    new_account = {
        "id": str(uuid4()),
        "name": account_data.name,
        "currency": account_data.currency,
        "balance_minor": 0,
        "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }

    accounts.append(new_account)
    response.headers["Location"] = f"/accounts/{new_account['id']}"

    return new_account
