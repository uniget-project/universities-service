import uuid

from app.abstractions.errors import UniversityNotFoundError
from app.abstractions.media import IMediaRepository
from app.abstractions.universities import IPublishedUniversityLookup
from app.services._media import MediaSet, group_media


class MediaService:
    def __init__(
        self, universities: IPublishedUniversityLookup, media: IMediaRepository
    ) -> None:
        self._universities = universities
        self._media = media

    async def list_published(self, university_id: uuid.UUID) -> MediaSet:
        if await self._universities.get_published(university_id) is None:
            raise UniversityNotFoundError("University not found")
        return group_media(await self._media.list_by_university(university_id))
