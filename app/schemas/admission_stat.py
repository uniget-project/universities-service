import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import Citizenship
from app.schemas.exam_requirement import Score, ScoredExam
from app.schemas.tuition import AcademicYear

MaxScore = Annotated[Decimal, Field(gt=0, max_digits=6, decimal_places=2)]
Count = Annotated[int, Field(ge=0, le=10_000_000)]


class AdmissionStatOut(BaseModel):
    id: uuid.UUID
    program_id: uuid.UUID
    academic_year: int
    citizenship: str | None
    exam: str
    max_score: Decimal
    passing_score: Decimal | None
    avg_score: Decimal | None
    places: int | None
    applicants: int | None
    admitted: int | None

    model_config = ConfigDict(from_attributes=True)


class AdmissionStatCreate(BaseModel):
    academic_year: AcademicYear
    citizenship: Citizenship | None = None
    exam: ScoredExam
    max_score: MaxScore
    passing_score: Score | None = None
    avg_score: Score | None = None
    places: Count | None = None
    applicants: Count | None = None
    admitted: Count | None = None


class AdmissionStatUpdate(BaseModel):
    academic_year: AcademicYear = None
    citizenship: Citizenship | None = None
    exam: ScoredExam = None
    max_score: MaxScore = None
    passing_score: Score | None = None
    avg_score: Score | None = None
    places: Count | None = None
    applicants: Count | None = None
    admitted: Count | None = None
