from fastapi import Depends

from app.core.config import settings
from app.db.minio import client
from app.db.session import SessionDep
from app.repositories.media_repository import MediaRepository
from app.repositories.media_storage import MinioMediaStorage
from app.repositories.university_repository import UniversityRepository
from app.services.media_admin_service import MediaAdminService
from app.services.media_service import MediaService
from app.use_cases.universities import get_university_repository

_storage = MinioMediaStorage(client, settings.MINIO_BUCKET)


def get_media_repository(session: SessionDep) -> MediaRepository:
    return MediaRepository(session)


def get_media_storage() -> MinioMediaStorage:
    return _storage


def get_media_service(
    universities: UniversityRepository = Depends(get_university_repository),
    media: MediaRepository = Depends(get_media_repository),
) -> MediaService:
    return MediaService(universities=universities, media=media)


def get_media_admin_service(
    universities: UniversityRepository = Depends(get_university_repository),
    media: MediaRepository = Depends(get_media_repository),
    storage: MinioMediaStorage = Depends(get_media_storage),
) -> MediaAdminService:
    return MediaAdminService(universities=universities, media=media, storage=storage)
