import uuid
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin


class OtherRequirement(EntityMixin, Base):
    __tablename__ = "other_requirements"
    __table_args__ = (
        UniqueConstraint(
            "program_id",
            "academic_year",
            "citizenship",
            "kind",
            postgresql_nulls_not_distinct=True,
        ),
        CheckConstraint(
            "(amount IS NULL) = (currency IS NULL)",
            name="ck_other_requirements_amount_currency",
        ),
    )

    program_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
    )
    academic_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    citizenship: Mapped[str | None] = mapped_column(String(16), nullable=True)
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    note_ru: Mapped[str | None] = mapped_column(Text, nullable=True)
    note_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
