import uuid
from typing import Any

from app.abstractions.cache import IUniversityCacheInvalidator
from app.abstractions.errors import UniversityNotFoundError
from app.abstractions.universities import IUniversityEditor
from app.models.universities import University
from app.schemas.enums import UniversityStatus
from app.services._cursor import decode_cursor
from app.services._page import Page, cut_page


class UniversityAdminService:
    def __init__(
        self, universities: IUniversityEditor, cache: IUniversityCacheInvalidator
    ) -> None:
        self._universities = universities
        self._cache = cache

    async def list_all(
        self,
        *,
        limit: int,
        status: UniversityStatus | None = None,
        cursor: str | None = None,
    ) -> Page[University]:
        before = decode_cursor(cursor) if cursor else None
        items = await self._universities.list_all(
            limit=limit + 1, status=status, before=before
        )
        return cut_page(items, limit)

    async def get(self, university_id: uuid.UUID) -> University:
        university = await self._universities.get(university_id)
        if university is None:
            raise UniversityNotFoundError("University not found")
        return university

    async def create(self, fields: dict[str, Any]) -> University:
        return await self._universities.create(fields)

    async def update(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> University:
        university = await self._universities.update(university_id, fields)
        if university is None:
            raise UniversityNotFoundError("University not found")
        await self._cache.drop(university_id)
        return university

    async def publish(self, university_id: uuid.UUID) -> University:
        return await self.update(university_id, {"status": UniversityStatus.PUBLISHED})
