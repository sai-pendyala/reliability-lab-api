from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import BigInteger, CheckConstraint, DateTime, text
from sqlmodel import Field, Relationship, SQLModel


class Transfer(SQLModel, table=True):
    __tablename__ = "transfers"

    __table_args__ = (
        CheckConstraint(
            "amount_minor > 0",
            name="transfers_amount_minor_check",
        ),
        CheckConstraint(
            "currency = 'INR'",
            name="transfers_currency_check",
        ),
        CheckConstraint(
            "source_account_id <> destination_account_id",
            name="transfers_check",
        ),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    source_account_id: UUID = Field(
        foreign_key="accounts.id",
    )

    destination_account_id: UUID = Field(
        foreign_key="accounts.id",
    )

    idempotency_record_id: UUID = Field(
        foreign_key="idempotency_records.id",
        unique=True,
    )

    amount_minor: int = Field(sa_type=BigInteger)

    currency: str = Field(default="INR", max_length=3)

    status: str = Field(
        default="POSTED",
        max_length=20,
        sa_column_kwargs={
            "server_default": text("'POSTED'"),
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

    source_account: "Account" = Relationship(
        back_populates="transfers_sent",
        sa_relationship_kwargs={
            "foreign_keys": "Transfer.source_account_id",
        },
    )

    destination_account: "Account" = Relationship(
        back_populates="transfers_received",
        sa_relationship_kwargs={
            "foreign_keys": "Transfer.destination_account_id",
        },
    )

    ledger_entries: list["LedgerEntry"] = Relationship(
        back_populates="transfer",
    )

    idempotency_record: "IdempotencyRecord" = Relationship(
        back_populates="transfer",
)