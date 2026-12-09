from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, CheckConstraint, DateTime, text
from sqlmodel import Field, Relationship, SQLModel


class Account(SQLModel, table=True):
    __tablename__ = "accounts"

    __table_args__ = (
        CheckConstraint(
            "length(trim(name)) > 0",
            name="ck_accounts_name_not_blank",
        ),
        CheckConstraint(
            "currency = 'INR'",
            name="ck_accounts_currency_inr",
        ),
        CheckConstraint(
            "balance_minor >= 0",
            name="ck_accounts_balance_nonnegative",
        ),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    name: str = Field(max_length=100)

    currency: str = Field(default="INR", max_length=3)

    balance_minor: int = Field(
        default=0,
        sa_type=BigInteger,
        sa_column_kwargs={
            "server_default": text("0"),
        },
    )

    created_at: datetime = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={
            "nullable": False,
            "server_default": text("CURRENT_TIMESTAMP"),
        },
    )

    transfers_sent: list["Transfer"] = Relationship(
        back_populates="source_account",
        sa_relationship_kwargs={
            "foreign_keys": "Transfer.source_account_id"
        }
    )

    transfers_received: list["Transfer"] = Relationship(
        back_populates="destination_account",
        sa_relationship_kwargs={
            "foreign_keys": "Transfer.destination_account_id"
        }
    )

    ledger_entries: list["LedgerEntry"] = Relationship(
        back_populates="account",
    )