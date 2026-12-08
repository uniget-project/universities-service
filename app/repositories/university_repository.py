import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.universities import University
from app.schemas.enums import UniversityStatus


class UniversityRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_published(
        self,
        *,
        limit: int,
        country: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[University]:
        stmt = select(University).where(University.status == UniversityStatus.PUBLISHED)
        if country is not None:
            stmt = stmt.where(University.country == country)
        if before is not None:
            stmt = stmt.where(
                tuple_(University.created_at, University.id) < tuple_(*before)
            )
        stmt = stmt.order_by(
            University.created_at.desc(), University.id.desc()
        ).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_published(self, university_id: uuid.UUID) -> University | None:
        result = await self._session.execute(
            select(University).where(
                University.id == university_id,
                University.status == UniversityStatus.PUBLISHED,
            )
        )
        return result.scalar_one_or_none()

    async def list_all(
        self,
        *,
        limit: int,
        status: UniversityStatus | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[University]:
        stmt = select(University)
        if status is not None:
            stmt = stmt.where(University.status == status)
        if before is not None:
            stmt = stmt.where(
                tuple_(University.created_at, University.id) < tuple_(*before)
            )
        stmt = stmt.order_by(
            University.created_at.desc(), University.id.desc()
        ).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get(self, university_id: uuid.UUID) -> University | None:
        return await self._session.get(University, university_id)

    async def create(self, fields: dict[str, Any]) -> University:
        university = University(**fields)
        self._session.add(university)
        await self._session.commit()
        return university

    async def update(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> University | None:
        university = await self._session.get(University, university_id)
        if university is None:
            return None
        for name, value in fields.items():
            setattr(university, name, value)
        await self._session.commit()
        return university
