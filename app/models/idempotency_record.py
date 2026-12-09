from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, Text, text
from sqlmodel import Field, Relationship, SQLModel


class IdempotencyRecord(SQLModel, table=True):
    __tablename__ = "idempotency_records"

    __table_args__ = (
        CheckConstraint(
            "length(trim(idempotency_key)) > 0",
            name="ck_idempotency_records_key_not_blank",
        ),
    )

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    idempotency_key: str = Field(
        max_length=255,
        unique=True,
    )

    request_fingerprint: str = Field(sa_type=Text)

    created_at: datetime = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={
            "nullable": False,
            "server_default": text("CURRENT_TIMESTAMP"),
        },
    )

    transfer: Optional["Transfer"] = Relationship(
        back_populates="idempotency_record",
        sa_relationship_kwargs={
            "uselist": False,
        },
    )