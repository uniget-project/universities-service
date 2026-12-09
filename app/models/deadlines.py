import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, SmallInteger, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin


class Deadline(EntityMixin, Base):
    __tablename__ = "deadlines"
    __table_args__ = (
        UniqueConstraint(
            "program_id",
            "academic_year",
            "kind",
            "citizenship",
            postgresql_nulls_not_distinct=True,
        ),
    )

    program_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("programs.id", ondelete="CASCADE"),
        nullable=False,
    )
    academic_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    citizenship: Mapped[str | None] = mapped_column(String(16), nullable=True)
    due_on: Mapped[date] = mapped_column(Date, nullable=False)
