import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import Currency, TuitionCategory

AcademicYear = Annotated[int, Field(ge=2000, le=2100)]
Amount = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=2)]


class TuitionOut(BaseModel):
    id: uuid.UUID
    program_id: uuid.UUID
    academic_year: int
    category: str
    amount_per_year: Decimal
    currency: str

    model_config = ConfigDict(from_attributes=True)


class TuitionCreate(BaseModel):
    academic_year: AcademicYear
    category: TuitionCategory
    amount_per_year: Amount
    currency: Currency


class TuitionUpdate(BaseModel):
    academic_year: AcademicYear = None
    category: TuitionCategory = None
    amount_per_year: Amount = None
    currency: Currency = None
