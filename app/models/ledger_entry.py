from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Index,
    UniqueConstraint,
    desc,
    text,
)
from sqlmodel import Field, Relationship, SQLModel


class LedgerEntry(SQLModel, table=True):
    __tablename__ = "ledger_entries"

    __table_args__ = (
        CheckConstraint(
            "entry_type IN ('DEBIT', 'CREDIT')",
            name="ledger_entries_entry_type_check",
        ),
        CheckConstraint(
            "amount_minor > 0",
            name="ledger_entries_amount_minor_check",
        ),
        CheckConstraint(
            "currency = 'INR'",
            name="ledger_entries_currency_check",
        ),
        UniqueConstraint(
            "transfer_id",
            "entry_type",
            name="ledger_entries_transfer_id_entry_type_key",
        ),
        Index(
            "ledger_entries_search",
            "account_id",
            desc("created_at"),
            desc("id"),
        ),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    transfer_id: UUID = Field(foreign_key="transfers.id")

    account_id: UUID = Field(foreign_key="accounts.id")

    entry_type: str = Field(max_length=6)

    amount_minor: int = Field(sa_type=BigInteger)

    currency: str = Field(default="INR", max_length=3)

    created_at: datetime = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={
            "nullable": False,
            "server_default": text("CURRENT_TIMESTAMP"),
        },
    )

    account: "Account" = Relationship(
        back_populates="ledger_entries",
    )

    transfer: "Transfer" = Relationship(
        back_populates="ledger_entries",
    )