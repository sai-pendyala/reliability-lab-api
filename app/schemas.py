from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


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


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    currency: Literal["INR"]
    balance_minor: int
    created_at: datetime


class LedgerEntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    account_id: UUID
    transfer_id: UUID
    entry_type: Literal["DEBIT", "CREDIT"]
    amount_minor: int
    currency: Literal["INR"]
    created_at: datetime


class TransferRead(BaseModel):
    id: UUID
    source_account_id: UUID
    destination_account_id: UUID
    amount_minor: int
    currency: Literal["INR"]
    status: Literal["POSTED"]
    created_at: datetime


class AccountListRead(BaseModel):
    items: list[AccountRead]


class LedgerEntryPageRead(BaseModel):
    items: list[LedgerEntryRead]
    limit: int
    offset: int
    total: int


class ProblemDetails(BaseModel):
    type: str
    title: str
    status: int
    detail: str
    instance: str | None = None
    code: str
