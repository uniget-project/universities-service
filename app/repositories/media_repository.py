import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.university_media import UniversityMedia


class MediaRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_university(
        self, university_id: uuid.UUID
    ) -> list[UniversityMedia]:
        result = await self._session.execute(
            select(UniversityMedia)
            .where(UniversityMedia.university_id == university_id)
            .order_by(UniversityMedia.position, UniversityMedia.created_at)
        )
        return list(result.scalars().all())

    async def get(self, media_id: uuid.UUID) -> UniversityMedia | None:
        return await self._session.get(UniversityMedia, media_id)

    async def create(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> UniversityMedia:
        media = UniversityMedia(university_id=university_id, **fields)
        self._session.add(media)
        await self._session.commit()
        return media

    async def update(
        self, media: UniversityMedia, fields: dict[str, Any]
    ) -> UniversityMedia:
        for name, value in fields.items():
            setattr(media, name, value)
        await self._session.commit()
        return media

    async def reorder(self, gallery: list[UniversityMedia]) -> None:
        for position, media in enumerate(gallery):
            media.position = position
        await self._session.commit()

    async def delete(self, media: UniversityMedia) -> None:
        await self._session.delete(media)
        await self._session.commit()
