import uuid
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Protocol, runtime_checkable

from app.models.admission_stats import AdmissionStat
from app.models.deadlines import Deadline
from app.models.exam_requirements import ExamRequirement
from app.models.other_requirements import OtherRequirement
from app.models.programs import Program
from app.models.scholarships import Scholarship
from app.models.tuition import Tuition
from app.models.universities import University
from app.schemas.enums import Chance, Citizenship, GroupStatus, Verdict
from app.schemas.match import CheckRequest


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


@dataclass
class ProgramFacts:
    university: University
    program: Program
    tuition: list[Tuition]
    exam_requirements: list[ExamRequirement]
    admission_stats: list[AdmissionStat]
    other_requirements: list[OtherRequirement]
    scholarships: list[Scholarship]
    deadlines: list[Deadline]
    today: date


@dataclass
class Price:
    amount: Decimal
    currency: str
    amount_in_budget_currency: Decimal | None
    fits_budget: bool | None


@dataclass
class ExamOption:
    exam: str
    subject: str | None
    min_score: Decimal
    max_score: Decimal
    your_score: Decimal | None = None
    approximate: bool = False

    @property
    def gap(self) -> Decimal | None:
        if self.your_score is None:
            return None
        return self.your_score - self.min_score


@dataclass
class ExamGroup:
    status: GroupStatus
    options: list[ExamOption]


@dataclass
class Check:
    university: University
    program: Program
    category: Citizenship
    requirements_year: int | None
    verdict: Verdict
    application_closed: bool
    exam_groups: list[ExamGroup]
    other_requirements: list[OtherRequirement]
    price: Price | None
    chance: Chance
    stats: list[AdmissionStat]
    scholarships: list[Scholarship]
    deadlines: list[Deadline]


@runtime_checkable
class IMatchRepository(Protocol):
    async def candidates(self, criteria: MatchCriteria) -> list[Candidate]: ...

    async def exam_requirements(
        self, program_ids: list[uuid.UUID]
    ) -> list[ExamRequirement]: ...

    async def admission_stats(self, program_ids: list[uuid.UUID]) -> list[AdmissionStat]: ...


@runtime_checkable
class IProgramFactsLookup(Protocol):
    async def get_facts(self, program_id: uuid.UUID) -> ProgramFacts | None: ...


@runtime_checkable
class IProgramChecker(Protocol):
    async def evaluate(self, facts: ProgramFacts, request: CheckRequest) -> Check: ...
