import uuid

from app.abstractions.errors import UniversityNotFoundError
from app.abstractions.universities import IUniversityRepository
from app.models.universities import University
from app.services._cursor import decode_cursor
from app.services._page import Page, cut_page


class UniversityService:
    def __init__(self, universities: IUniversityRepository) -> None:
        self._universities = universities

    async def list_published(
        self,
        *,
        limit: int,
        country: str | None = None,
        cursor: str | None = None,
    ) -> Page[University]:
        before = decode_cursor(cursor) if cursor else None
        items = await self._universities.list_published(
            limit=limit + 1, country=country, before=before
        )
        return cut_page(items, limit)

    async def search(self, query: str, *, limit: int) -> list[University]:
        return await self._universities.search_published(query, limit=limit)

    async def get_published(self, university_id: uuid.UUID) -> University:
        university = await self._universities.get_published(university_id)
        if university is None:
            raise UniversityNotFoundError("University not found")
        return university
