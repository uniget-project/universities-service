from dataclasses import dataclass

from app.models.university_media import UniversityMedia
from app.schemas.enums import MediaKind


@dataclass(slots=True)
class MediaSet:
    logo: UniversityMedia | None
    gallery: list[UniversityMedia]


def group_media(items: list[UniversityMedia]) -> MediaSet:
    return MediaSet(
        logo=next((item for item in items if item.kind == MediaKind.LOGO), None),
        gallery=[item for item in items if item.kind == MediaKind.GALLERY],
    )
