import uuid
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, HttpUrl

Name = Annotated[str, Field(min_length=1, max_length=255)]
City = Annotated[str, Field(min_length=1, max_length=128)]
Country = Annotated[str, Field(pattern="^[A-Z]{2}$")]
Website = Annotated[
    str, AfterValidator(lambda url: str(HttpUrl(url))), Field(max_length=2048)
]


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


class UniversityAdminOut(UniversityOut):
    status: str
    created_at: datetime
    updated_at: datetime


class UniversityPageSchema(BaseModel):
    items: list[UniversityCard]
    next_cursor: str | None


class UniversityAdminPageSchema(BaseModel):
    items: list[UniversityAdminOut]
    next_cursor: str | None


class UniversityCreate(BaseModel):
    name_ru: Name
    name_en: Name
    country: Country
    city: City
    description_ru: str | None = None
    description_en: str | None = None
    website: Website | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class UniversityUpdate(BaseModel):
    name_ru: Name = None
    name_en: Name = None
    country: Country = None
    city: City = None
    description_ru: str | None = None
    description_en: str | None = None
    website: Website | None = None

    model_config = ConfigDict(str_strip_whitespace=True)
