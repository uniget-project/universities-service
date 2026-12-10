import uuid
from decimal import Decimal
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.schemas.enums import Citizenship, Exam, Subject
from app.schemas.tuition import AcademicYear

Score = Annotated[Decimal, Field(ge=0, max_digits=6, decimal_places=2)]
AltGroup = Annotated[int, Field(ge=1, le=100)]


def _not_gpa(exam: Exam) -> Exam:
    if exam == Exam.GPA:
        raise ValueError("GPA is not an exam score")
    return exam


ScoredExam = Annotated[Exam, AfterValidator(_not_gpa)]


class ExamRequirementOut(BaseModel):
    id: uuid.UUID
    program_id: uuid.UUID
    academic_year: int
    citizenship: str | None
    exam: str
    subject: str | None
    min_score: Decimal
    max_score: Decimal
    alt_group: int

    model_config = ConfigDict(from_attributes=True)


class ExamRequirementCreate(BaseModel):
    academic_year: AcademicYear
    citizenship: Citizenship | None = None
    exam: Exam
    subject: Subject | None = None
    min_score: Score
    max_score: Score
    alt_group: AltGroup


class ExamRequirementUpdate(BaseModel):
    academic_year: AcademicYear = None
    citizenship: Citizenship | None = None
    exam: Exam = None
    subject: Subject | None = None
    min_score: Score = None
    max_score: Score = None
    alt_group: AltGroup = None
