import uuid
from dataclasses import dataclass

from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.exchange_rates import IExchangeRateLookup
from app.abstractions.matching import IProgramFactsLookup
from app.models.admission_stats import AdmissionStat
from app.models.deadlines import Deadline
from app.models.other_requirements import OtherRequirement
from app.models.programs import Program
from app.models.scholarships import Scholarship
from app.models.tuition import Tuition
from app.models.universities import University
from app.schemas.enums import Chance, Citizenship, DeadlineKind, Verdict
from app.schemas.match import CheckRequest
from app.services.eligibility import (
    ExamGroup,
    Price,
    category_of,
    chance,
    exam_groups,
    exam_requirements,
    exam_stats,
    for_category,
    latest,
    other_requirements,
    prefer_category,
    price,
    verdict,
)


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


class CheckService:
    def __init__(self, catalog: IProgramFactsLookup, rates: IExchangeRateLookup) -> None:
        self._catalog = catalog
        self._rates = rates

    async def check(self, program_id: uuid.UUID, request: CheckRequest) -> Check:
        facts = await self._catalog.get_facts(program_id)
        if facts is None:
            raise ProgramNotFoundError("Program not found")
        category = category_of(facts.university.country, request.citizenship_country)
        requirements = exam_requirements(facts.exam_requirements, category)
        groups = exam_groups(
            requirements,
            {(item.exam, item.subject): item.score for item in request.scores},
            request.gpa,
        )
        stats = exam_stats(facts.admission_stats, category)
        totals = {item.exam: item.score for item in request.scores if item.subject is None}
        tuition = latest(facts.tuition, category)
        deadlines = prefer_category(
            for_category(facts.deadlines, category),
            lambda item: (item.academic_year, item.kind),
        )
        close = max(
            (item for item in deadlines if item.kind == DeadlineKind.APPLICATION_CLOSE),
            key=lambda item: item.academic_year,
            default=None,
        )
        return Check(
            university=facts.university,
            program=facts.program,
            category=category,
            requirements_year=requirements[0].academic_year if requirements else None,
            verdict=verdict(groups),
            application_closed=close is not None and close.due_on < facts.today,
            exam_groups=groups,
            other_requirements=sorted(
                other_requirements(facts.other_requirements, category),
                key=lambda item: item.kind,
            ),
            price=await self._price(tuition[0], request) if tuition else None,
            chance=chance(stats, totals),
            stats=stats,
            scholarships=latest(facts.scholarships, category),
            deadlines=sorted(
                (item for item in deadlines if item.due_on >= facts.today),
                key=lambda item: item.due_on,
            ),
        )

    async def _price(self, tuition: Tuition, request: CheckRequest) -> Price:
        tuition_rate = await self._rates.get(tuition.currency)
        budget_rate = None
        if request.budget is not None:
            rate = await self._rates.get(request.budget.currency)
            budget_rate = rate.rate_to_usd if rate else None
        return price(
            tuition.amount_per_year,
            tuition.currency,
            tuition_rate.rate_to_usd if tuition_rate else None,
            request.budget,
            budget_rate,
        )
