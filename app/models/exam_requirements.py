import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, Index, Numeric, SmallInteger, String, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin


class ExamRequirement(EntityMixin, Base):
    __tablename__ = "exam_requirements"
    __table_args__ = (
        Index(
            "uq_exam_requirements_exam",
            "program_id",
            "academic_year",
            "citizenship",
            "exam",
            "subject",
            unique=True,
            postgresql_where=text("exam <> 'gpa'"),
            postgresql_nulls_not_distinct=True,
        ),
        Index(
            "uq_exam_requirements_gpa",
            "program_id",
            "academic_year",
            "citizenship",
            "exam",
            "max_score",
            unique=True,
            postgresql_where=text("exam = 'gpa'"),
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
    subject: Mapped[str | None] = mapped_column(String(64), nullable=True)
    min_score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    max_score: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    alt_group: Mapped[int] = mapped_column(SmallInteger, nullable=False)
