from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.abstractions.exchange_rates import IExchangeRateLookup
from app.abstractions.matching import Candidate, IMatchRepository, MatchCriteria
from app.models.admission_stats import AdmissionStat
from app.models.exam_requirements import ExamRequirement
from app.models.programs import Program
from app.models.universities import University
from app.schemas.enums import Chance
from app.schemas.match import MatchRequest

CIS = frozenset({"KZ", "RU", "KG", "UZ", "BY", "TJ", "AM", "AZ", "MD"})
MATCH_LIMIT = 50

_LEVELS = [Chance.LOW, Chance.MEDIUM, Chance.HIGH]
_CHANCE_POINTS = {Chance.HIGH: 3, Chance.MEDIUM: 2, Chance.UNKNOWN: 1, Chance.LOW: 0}


@dataclass
class Price:
    amount: Decimal
    currency: str
    amount_in_budget_currency: Decimal | None


@dataclass
class Match:
    university: University
    program: Program
    price: Price | None
    chance: Chance
    has_scholarships: bool
    application_deadline: date | None
    missing_exams: list[list[ExamRequirement]]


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
            missing = _missing_exams(
                _latest(requirements[program_id], candidate.category), scores
            )
            if missing is None:
                continue
            matches.append(
                Match(
                    university=candidate.university,
                    program=candidate.program,
                    price=_price(candidate, budget_rate),
                    chance=_chance(_latest(stats[program_id], candidate.category), totals),
                    has_scholarships=candidate.has_scholarships,
                    application_deadline=candidate.application_close,
                    missing_exams=missing,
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
        + (2 if not match.missing_exams else 0)
    )


def _by_program(rows: list) -> defaultdict:
    grouped = defaultdict(list)
    for row in rows:
        grouped[row.program_id].append(row)
    return grouped


def _latest(rows: list, category: str) -> list:
    rows = [row for row in rows if row.citizenship in (category, None)]
    year = max((row.academic_year for row in rows), default=None)
    return [row for row in rows if row.academic_year == year]


def _missing_exams(
    requirements: list[ExamRequirement], scores: dict[tuple, Decimal]
) -> list[list[ExamRequirement]] | None:
    groups = defaultdict(list)
    for requirement in requirements:
        groups[requirement.alt_group].append(requirement)
    missing = []
    for group in groups.values():
        passed = [
            scores[(item.exam, item.subject)] >= item.min_score
            for item in group
            if (item.exam, item.subject) in scores
        ]
        if not passed:
            missing.append(group)
        elif not any(passed):
            return None
    return missing


def _chance(stats: list[AdmissionStat], totals: dict[str, Decimal]) -> Chance:
    by_exam = {
        stat.exam: stat for stat in sorted(stats, key=lambda stat: stat.citizenship is not None)
    }
    levels = [
        _level(totals[exam], stat) for exam, stat in by_exam.items() if exam in totals
    ]
    known = [level for level in levels if level is not None]
    return max(known, key=_LEVELS.index, default=Chance.UNKNOWN)


def _level(score: Decimal, stat: AdmissionStat) -> Chance | None:
    if stat.avg_score is not None and score >= stat.avg_score:
        return Chance.HIGH
    if stat.passing_score is not None and score >= stat.passing_score:
        return Chance.MEDIUM
    if stat.avg_score is None and stat.passing_score is None:
        return None
    return Chance.LOW


def _price(candidate: Candidate, budget_rate: Decimal | None) -> Price | None:
    if candidate.amount is None:
        return None
    converted = None
    if budget_rate and candidate.rate_to_usd is not None:
        converted = (candidate.amount * candidate.rate_to_usd / budget_rate).quantize(
            Decimal("0.01")
        )
    return Price(
        amount=candidate.amount,
        currency=candidate.currency,
        amount_in_budget_currency=converted,
    )
