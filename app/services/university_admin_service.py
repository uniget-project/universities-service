import uuid
from typing import Any

from app.abstractions.errors import UniversityNotFoundError
from app.abstractions.universities import IUniversityEditor
from app.models.universities import University
from app.schemas.enums import UniversityStatus


class UniversityAdminService:
    def __init__(self, universities: IUniversityEditor) -> None:
        self._universities = universities

    async def create(self, fields: dict[str, Any]) -> University:
        return await self._universities.create(fields)

    async def update(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> University:
        university = await self._universities.update(university_id, fields)
        if university is None:
            raise UniversityNotFoundError("University not found")
        return university

    async def publish(self, university_id: uuid.UUID) -> University:
        return await self.update(university_id, {"status": UniversityStatus.PUBLISHED})
