import uuid

from pydantic import BaseModel, ConfigDict, Field, computed_field

from app.core.config import settings


class MediaOut(BaseModel):
    id: uuid.UUID
    university_id: uuid.UUID
    kind: str
    position: int
    key: str = Field(exclude=True)

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def url(self) -> str:
        return f"{settings.MINIO_PUBLIC_URL}/{settings.MINIO_BUCKET}/{self.key}"


class MediaSetOut(BaseModel):
    logo: MediaOut | None
    gallery: list[MediaOut]

    model_config = ConfigDict(from_attributes=True)


class GalleryOrder(BaseModel):
    ids: list[uuid.UUID]
