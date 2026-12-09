import uuid
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import Citizenship, ScholarshipKind
from app.schemas.tuition import AcademicYear
from app.schemas.university import Name

Coverage = Annotated[int, Field(ge=1, le=100)]
Places = Annotated[int, Field(ge=1, le=100_000)]


class ScholarshipOut(BaseModel):
    id: uuid.UUID
    program_id: uuid.UUID
    academic_year: int
    citizenship: str | None
    kind: str
    name_ru: str
    name_en: str
    coverage_percent: int
    places: int | None

    model_config = ConfigDict(from_attributes=True)


class ScholarshipCreate(BaseModel):
    academic_year: AcademicYear
    citizenship: Citizenship | None = None
    kind: ScholarshipKind
    name_ru: Name
    name_en: Name
    coverage_percent: Coverage
    places: Places | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class ScholarshipUpdate(BaseModel):
    academic_year: AcademicYear = None
    citizenship: Citizenship | None = None
    kind: ScholarshipKind = None
    name_ru: Name = None
    name_en: Name = None
    coverage_percent: Coverage = None
    places: Places | None = None

    model_config = ConfigDict(str_strip_whitespace=True)
