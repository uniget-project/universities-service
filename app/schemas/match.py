import uuid
from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import Chance, Currency, Degree, Exam, StudyField, Subject
from app.schemas.exam_requirement import Score
from app.schemas.program import Language
from app.schemas.university import Country, UniversityCard

BudgetAmount = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]


class Budget(BaseModel):
    amount: BudgetAmount
    currency: Currency


class ExamScore(BaseModel):
    exam: Exam
    subject: Subject | None = None
    score: Score


class MatchRequest(BaseModel):
    citizenship_country: Country
    degree: Degree
    fields: list[StudyField] | None = Field(None, max_length=len(StudyField))
    languages: list[Language] | None = Field(None, max_length=10)
    countries: list[Country] | None = Field(None, max_length=50)
    budget: Budget | None = None
    scores: list[ExamScore] = Field([], max_length=30)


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
