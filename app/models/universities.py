from datetime import datetime

from sqlalchemy import Computed, DateTime, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin
from app.schemas.enums import UniversityStatus


class University(EntityMixin, Base):
    __tablename__ = "universities"
    __table_args__ = (
        Index("ix_universities_status_created", "status", "created_at", "id"),
        Index("ix_universities_email_domains", "email_domains", postgresql_using="gin"),
        Index("ix_universities_search_vector", "search_vector", postgresql_using="gin"),
    )

    name_ru: Mapped[str] = mapped_column(String(255), nullable=False)
    name_en: Mapped[str] = mapped_column(String(255), nullable=False)
    description_ru: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    country: Mapped[str] = mapped_column(String(2), index=True, nullable=False)
    city: Mapped[str] = mapped_column(String(128), nullable=False)
    website: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    status: Mapped[str] = mapped_column(
        String(16), default=UniversityStatus.DRAFT, nullable=False
    )
    source_url: Mapped[str | None] = mapped_column(String(2048), unique=True, nullable=True)
    last_parsed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    email_domains: Mapped[list[str]] = mapped_column(
        ARRAY(String(253)), default=list, server_default="{}", nullable=False
    )
    search_vector: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed(
            "setweight(to_tsvector('simple', name_ru || ' ' || name_en), 'A')"
            " || setweight(to_tsvector('russian', coalesce(description_ru, '')), 'B')"
            " || setweight(to_tsvector('english', coalesce(description_en, '')), 'B')",
            persisted=True,
        ),
        deferred=True,
    )
