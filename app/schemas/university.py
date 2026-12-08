import uuid

from pydantic import BaseModel, ConfigDict


class UniversityCard(BaseModel):
    id: uuid.UUID
    name_ru: str
    name_en: str
    country: str
    city: str

    model_config = ConfigDict(from_attributes=True)


class UniversityOut(UniversityCard):
    description_ru: str | None
    description_en: str | None
    website: str | None


class UniversityPageSchema(BaseModel):
    items: list[UniversityCard]
    next_cursor: str | None
