import uuid

from sqlalchemy import Computed, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin


class Program(EntityMixin, Base):
    __tablename__ = "programs"
    __table_args__ = (
        Index("ix_programs_search_vector", "search_vector", postgresql_using="gin"),
    )

    university_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("universities.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    name_ru: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    degree: Mapped[str] = mapped_column(String(16), nullable=False)
    field: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    language: Mapped[str] = mapped_column(String(2), nullable=False)
    duration_months: Mapped[int] = mapped_column(nullable=False)
    search_vector: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed(
            "setweight(to_tsvector('russian', name_ru), 'B')"
            " || setweight(to_tsvector('english', name_en), 'B')",
            persisted=True,
        ),
        deferred=True,
    )
