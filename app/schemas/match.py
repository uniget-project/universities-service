import uuid
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.admission_stat import AdmissionStatOut
from app.schemas.deadline import DeadlineOut
from app.schemas.enums import (
    Chance,
    Currency,
    Degree,
    GroupStatus,
    StudyField,
    Subject,
    Verdict,
)
from app.schemas.exam_requirement import Score, ScoredExam
from app.schemas.other_requirement import OtherRequirementOut
from app.schemas.program import Language
from app.schemas.scholarship import ScholarshipOut
from app.schemas.university import Country, UniversityCard

BudgetAmount = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]
GpaScore = Annotated[Decimal, Field(gt=0, max_digits=6, decimal_places=2)]


class Budget(BaseModel):
    amount: BudgetAmount
    currency: Currency


class ExamScore(BaseModel):
    exam: ScoredExam
    subject: Subject | None = None
    score: Score


class Gpa(BaseModel):
    value: GpaScore
    scale: GpaScore

    @model_validator(mode="after")
    def check_value(self) -> "Gpa":
        if self.value > self.scale:
            raise ValueError("value must not exceed scale")
        return self


class MatchRequest(BaseModel):
    citizenship_country: Country
    degree: Degree
    fields: list[StudyField] | None = Field(None, max_length=len(StudyField))
    languages: list[Language] | None = Field(None, max_length=10)
    countries: list[Country] | None = Field(None, max_length=50)
    budget: Budget | None = None
    scores: list[ExamScore] = Field([], max_length=30)
    gpa: Gpa | None = None


class CheckRequest(BaseModel):
    citizenship_country: Country
    scores: list[ExamScore] = Field([], max_length=30)
    gpa: Gpa | None = None
    budget: Budget | None = None


class ProgramCard(BaseModel):
    id: uuid.UUID
    name_ru: str
    name_en: str
    degree: str
    field: str
    language: str

    model_config = ConfigDict(from_attributes=True)


class PriceOut(BaseModel):
    amount: Decimal
    currency: str
    amount_in_budget_currency: Decimal | None

    model_config = ConfigDict(from_attributes=True)


class ExamOptionOut(BaseModel):
    exam: str
    subject: str | None
    min_score: Decimal
    max_score: Decimal

    model_config = ConfigDict(from_attributes=True)


class MatchOut(BaseModel):
    university: UniversityCard
    program: ProgramCard
    price: PriceOut | None
    chance: Chance
    has_scholarships: bool
    application_deadline: date | None
    missing_exams: list[list[ExamOptionOut]]

    model_config = ConfigDict(from_attributes=True)


class CheckPriceOut(PriceOut):
    fits_budget: bool | None


class CheckOptionOut(ExamOptionOut):
    your_score: Decimal | None
    gap: Decimal | None
    approximate: bool


class ExamGroupOut(BaseModel):
    status: GroupStatus
    options: list[CheckOptionOut]

    model_config = ConfigDict(from_attributes=True)


class CheckOut(BaseModel):
    university: UniversityCard
    program: ProgramCard
    category: str
    requirements_year: int | None
    verdict: Verdict
    application_closed: bool
    exam_groups: list[ExamGroupOut]
    other_requirements: list[OtherRequirementOut]
    price: CheckPriceOut | None
    chance: Chance
    stats: list[AdmissionStatOut]
    scholarships: list[ScholarshipOut]
    deadlines: list[DeadlineOut]

    model_config = ConfigDict(from_attributes=True)
