from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlmodel import Session, select
from sqlalchemy import func

from app.schemas import (
    AccountCreate,
    AccountRead,
    AccountListRead,
    LedgerEntryPageRead,
    ProblemDetails,
)
from app.db.session import get_session
from app.models.account import Account
from app.models.ledger_entry import LedgerEntry

router = APIRouter()


def problem_response(description: str):
    return {
        "description": description,
        "content": {
            "application/problem+json": {"schema": ProblemDetails.model_json_schema()}
        },
    }


@router.get("/accounts", response_model=AccountListRead)
def get_accounts(session: Annotated[Session, Depends(get_session)]):
    statement = select(Account).order_by(Account.created_at, Account.id)
    account_records = session.exec(statement).all()

    return {"items": account_records}


@router.get(
    "/accounts/{account_id}",
    response_model=AccountRead,
    responses={
        404: problem_response("Account not found"),
        422: problem_response("Path parameter validation failed"),
    },
)
def get_account(account_id: UUID, session: Annotated[Session, Depends(get_session)]):
    account = session.get(Account, account_id)

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return account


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
    session: Annotated[Session, Depends(get_session)],
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    account = session.get(Account, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")

    count_statement = (
        select(func.count())
        .select_from(LedgerEntry)
        .where(LedgerEntry.account_id == account_id)
    )
    total = session.exec(count_statement).one()

    statement = (
        select(LedgerEntry)
        .where(LedgerEntry.account_id == account_id)
        .order_by(LedgerEntry.created_at.desc(), LedgerEntry.id.desc())
        .offset(offset)
        .limit(limit)
    )

    page_entries = session.exec(statement).all()

    return {
        "items": page_entries,
        "limit": limit,
        "offset": offset,
        "total": total,
    }


@router.post(
    "/accounts",
    status_code=status.HTTP_201_CREATED,
    response_model=AccountRead,
    responses={
        400: problem_response("Malformed JSON"),
        422: problem_response("Request validation failed"),
    },
)
def create_account(
    account_data: AccountCreate,
    response: Response,
    session: Annotated[Session, Depends(get_session)],
):
    account = Account(name=account_data.name, currency=account_data.currency)

    session.add(account)
    session.commit()
    session.refresh(account)

    response.headers["Location"] = f"/accounts/{account.id}"

    return account
