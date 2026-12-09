import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, SmallInteger, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin


class AdmissionStat(EntityMixin, Base):
    __tablename__ = "admission_stats"
    __table_args__ = (
        UniqueConstraint(
            "program_id",
            "academic_year",
            "citizenship",
            "exam",
            postgresql_nulls_not_distinct=True,
        ),
    )

    program_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
    )
    academic_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    citizenship: Mapped[str | None] = mapped_column(String(16), nullable=True)
    exam: Mapped[str] = mapped_column(String(16), nullable=False)
    max_score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    passing_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)
    avg_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 2), nullable=True)
    places: Mapped[int | None] = mapped_column(nullable=True)
    applicants: Mapped[int | None] = mapped_column(nullable=True)
    admitted: Mapped[int | None] = mapped_column(nullable=True)
