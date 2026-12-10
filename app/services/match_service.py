from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.abstractions.exchange_rates import IExchangeRateLookup
from app.abstractions.matching import IMatchRepository, MatchCriteria
from app.models.programs import Program
from app.models.universities import University
from app.schemas.enums import Chance, GroupStatus, Verdict
from app.schemas.match import MatchRequest
from app.services.eligibility import (
    CIS,
    ExamOption,
    Price,
    chance,
    exam_groups,
    exam_requirements,
    exam_stats,
    price,
    verdict,
)

MATCH_LIMIT = 50

_CHANCE_POINTS = {Chance.HIGH: 3, Chance.MEDIUM: 2, Chance.UNKNOWN: 1, Chance.LOW: 0}


@dataclass
class Match:
    university: University
    program: Program
    price: Price | None
    chance: Chance
    has_scholarships: bool
    application_deadline: date | None
    missing_exams: list[list[ExamOption]]
    verdict: Verdict


class MatchService:
    def __init__(self, catalog: IMatchRepository, rates: IExchangeRateLookup) -> None:
        self._catalog = catalog
        self._rates = rates

    async def match(self, request: MatchRequest) -> list[Match]:
        budget_rate = None
        if request.budget is not None:
            rate = await self._rates.get(request.budget.currency)
            budget_rate = rate.rate_to_usd if rate else None
        candidates = await self._catalog.candidates(
            MatchCriteria(
                degree=request.degree,
                domestic_country=request.citizenship_country,
                cis_countries=CIS if request.citizenship_country in CIS else frozenset(),
                fields=request.fields,
                languages=request.languages,
                countries=request.countries,
                budget_usd=request.budget.amount * budget_rate if budget_rate else None,
            )
        )
        program_ids = [candidate.program.id for candidate in candidates]
        requirements = _by_program(await self._catalog.exam_requirements(program_ids))
        stats = _by_program(await self._catalog.admission_stats(program_ids))
        scores = {(item.exam, item.subject): item.score for item in request.scores}
        totals = {item.exam: item.score for item in request.scores if item.subject is None}

        matches = []
        for candidate in candidates:
            program_id = candidate.program.id
            groups = exam_groups(
                exam_requirements(requirements[program_id], candidate.category),
                scores,
                request.gpa,
            )
            outcome = verdict(groups)
            if outcome == Verdict.NOT_ELIGIBLE:
                continue
            matches.append(
                Match(
                    university=candidate.university,
                    program=candidate.program,
                    price=price(
                        candidate.amount,
                        candidate.currency,
                        candidate.rate_to_usd,
                        request.budget,
                        budget_rate,
                    ),
                    chance=chance(exam_stats(stats[program_id], candidate.category), totals),
                    has_scholarships=candidate.has_scholarships,
                    application_deadline=candidate.application_close,
                    missing_exams=[
                        group.options
                        for group in groups
                        if group.status == GroupStatus.MISSING
                    ],
                    verdict=outcome,
                )
            )
        budget = request.budget.amount if request.budget else None
        matches.sort(key=lambda match: _weight(match, budget), reverse=True)
        return matches[:MATCH_LIMIT]


def _weight(match: Match, budget: Decimal | None) -> float:
    margin = 0.0
    if budget and match.price and match.price.amount_in_budget_currency is not None:
        margin = float(1 - match.price.amount_in_budget_currency / budget)
    return (
        _CHANCE_POINTS[match.chance]
        + margin
        + (1 if match.has_scholarships else 0)
        + (2 if match.verdict == Verdict.ELIGIBLE else 0)
    )


def _by_program(rows: list) -> defaultdict:
    grouped = defaultdict(list)
    for row in rows:
        grouped[row.program_id].append(row)
    return grouped
