import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import Citizenship, Currency, RequirementKind
from app.schemas.tuition import AcademicYear, Amount

Note = Annotated[str, Field(min_length=1, max_length=2000)]


class OtherRequirementOut(BaseModel):
    id: uuid.UUID
    program_id: uuid.UUID
    academic_year: int
    citizenship: str | None
    kind: str
    note_ru: str | None
    note_en: str | None
    amount: Decimal | None
    currency: str | None

    model_config = ConfigDict(from_attributes=True)


class OtherRequirementCreate(BaseModel):
    academic_year: AcademicYear
    citizenship: Citizenship | None = None
    kind: RequirementKind
    note_ru: Note | None = None
    note_en: Note | None = None
    amount: Amount | None = None
    currency: Currency | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class OtherRequirementUpdate(BaseModel):
    academic_year: AcademicYear = None
    citizenship: Citizenship | None = None
    kind: RequirementKind = None
    note_ru: Note | None = None
    note_en: Note | None = None
    amount: Amount | None = None
    currency: Currency | None = None

    model_config = ConfigDict(str_strip_whitespace=True)
