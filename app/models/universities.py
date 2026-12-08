from datetime import datetime

from sqlalchemy import DateTime, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import EntityMixin
from app.schemas.enums import UniversityStatus


class University(EntityMixin, Base):
    __tablename__ = "universities"
    __table_args__ = (
        Index("ix_universities_status_created", "status", "created_at", "id"),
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
