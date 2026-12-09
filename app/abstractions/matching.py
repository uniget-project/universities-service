import uuid
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol, runtime_checkable

from app.models.admission_stats import AdmissionStat
from app.models.exam_requirements import ExamRequirement
from app.models.programs import Program
from app.models.universities import University


@dataclass(frozen=True)
class MatchCriteria:
    degree: str
    domestic_country: str
    cis_countries: frozenset[str]
    fields: list[str] | None = None
    languages: list[str] | None = None
    countries: list[str] | None = None
    budget_usd: Decimal | None = None


@dataclass
class Candidate:
    university: University
    program: Program
    category: str
    amount: Decimal | None
    currency: str | None
    rate_to_usd: Decimal | None
    application_close: date | None
    has_scholarships: bool


@runtime_checkable
class IMatchRepository(Protocol):
    async def candidates(self, criteria: MatchCriteria) -> list[Candidate]: ...

    async def exam_requirements(
        self, program_ids: list[uuid.UUID]
    ) -> list[ExamRequirement]: ...

    async def admission_stats(self, program_ids: list[uuid.UUID]) -> list[AdmissionStat]: ...
