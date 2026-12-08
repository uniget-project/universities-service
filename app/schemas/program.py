import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import Degree, StudyField
from app.schemas.university import Name

Language = Annotated[str, Field(pattern="^[a-z]{2}$")]
Duration = Annotated[int, Field(ge=1, le=120)]


class ProgramOut(BaseModel):
    id: uuid.UUID
    university_id: uuid.UUID
    name_ru: str
    name_en: str
    degree: str
    field: str
    language: str
    duration_months: int

    model_config = ConfigDict(from_attributes=True)


class ProgramPageSchema(BaseModel):
    items: list[ProgramOut]
    next_cursor: str | None


class ProgramCreate(BaseModel):
    name_ru: Name
    name_en: Name
    degree: Degree
    field: StudyField
    language: Language
    duration_months: Duration

    model_config = ConfigDict(str_strip_whitespace=True)


class ProgramUpdate(BaseModel):
    name_ru: Name = None
    name_en: Name = None
    degree: Degree = None
    field: StudyField = None
    language: Language = None
    duration_months: Duration = None

    model_config = ConfigDict(str_strip_whitespace=True)
