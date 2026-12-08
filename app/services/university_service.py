import uuid
from dataclasses import dataclass

from app.abstractions.errors import UniversityNotFoundError
from app.abstractions.universities import IUniversityRepository
from app.models.universities import University
from app.services._cursor import decode_cursor, encode_cursor


@dataclass(slots=True)
class UniversityPage:
    items: list[University]
    next_cursor: str | None


class UniversityService:
    def __init__(self, universities: IUniversityRepository) -> None:
        self._universities = universities

    async def list_published(
        self,
        *,
        limit: int,
        country: str | None = None,
        cursor: str | None = None,
    ) -> UniversityPage:
        before = decode_cursor(cursor) if cursor else None
        items = await self._universities.list_published(
            limit=limit + 1, country=country, before=before
        )
        next_cursor = None
        if len(items) > limit:
            items = items[:limit]
            last = items[-1]
            next_cursor = encode_cursor(last.created_at, last.id)
        return UniversityPage(items=items, next_cursor=next_cursor)

    async def get_published(self, university_id: uuid.UUID) -> University:
        university = await self._universities.get_published(university_id)
        if university is None:
            raise UniversityNotFoundError("University not found")
        return university
