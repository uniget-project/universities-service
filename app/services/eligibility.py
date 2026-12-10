from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal

from app.models.admission_stats import AdmissionStat
from app.models.exam_requirements import ExamRequirement
from app.models.other_requirements import OtherRequirement
from app.schemas.enums import Chance, Citizenship, Exam, GroupStatus, Verdict
from app.schemas.match import Budget, Gpa

CIS = frozenset({"KZ", "RU", "KG", "UZ", "BY", "TJ", "AM", "AZ", "MD"})

_LEVELS = [Chance.LOW, Chance.MEDIUM, Chance.HIGH]
_CENT = Decimal("0.01")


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


def category_of(country: str, citizenship_country: str) -> Citizenship:
    if country == citizenship_country:
        return Citizenship.DOMESTIC
    if country in CIS and citizenship_country in CIS:
        return Citizenship.CIS
    return Citizenship.INTERNATIONAL


def for_category(rows: list, category: str) -> list:
    return [row for row in rows if row.citizenship in (category, None)]


def latest(rows: list, category: str) -> list:
    rows = for_category(rows, category)
    year = max((row.academic_year for row in rows), default=None)
    return [row for row in rows if row.academic_year == year]


def prefer_category(rows: list, key: Callable) -> list:
    chosen = {
        key(row): row for row in sorted(rows, key=lambda row: row.citizenship is not None)
    }
    return list(chosen.values())


def exam_requirements(
    rows: list[ExamRequirement], category: str
) -> list[ExamRequirement]:
    return prefer_category(latest(rows, category), _requirement_key)


def exam_stats(rows: list[AdmissionStat], category: str) -> list[AdmissionStat]:
    return prefer_category(latest(rows, category), lambda stat: stat.exam)


def other_requirements(
    rows: list[OtherRequirement], category: str
) -> list[OtherRequirement]:
    return prefer_category(latest(rows, category), lambda item: item.kind)


def exam_groups(
    requirements: list[ExamRequirement],
    scores: dict[tuple, Decimal],
    gpa: Gpa | None,
) -> list[ExamGroup]:
    grouped = defaultdict(list)
    for requirement in requirements:
        grouped[requirement.alt_group].append(requirement)
    groups = []
    for alt_group in sorted(grouped):
        options = [_option(item, scores) for item in grouped[alt_group]]
        if gpa is not None:
            _score_gpa([option for option in options if option.exam == Exam.GPA], gpa)
        groups.append(ExamGroup(status=_status(options), options=options))
    return groups


def verdict(groups: list[ExamGroup]) -> Verdict:
    statuses = {group.status for group in groups}
    if GroupStatus.FAILED in statuses:
        return Verdict.NOT_ELIGIBLE
    if not groups or GroupStatus.MISSING in statuses:
        return Verdict.INCOMPLETE
    return Verdict.ELIGIBLE


def chance(stats: list[AdmissionStat], totals: dict[str, Decimal]) -> Chance:
    levels = [_level(totals[stat.exam], stat) for stat in stats if stat.exam in totals]
    known = [level for level in levels if level is not None]
    return max(known, key=_LEVELS.index, default=Chance.UNKNOWN)


def price(
    amount: Decimal | None,
    currency: str | None,
    rate_to_usd: Decimal | None,
    budget: Budget | None,
    budget_rate: Decimal | None,
) -> Price | None:
    if amount is None:
        return None
    converted = None
    if budget is not None and budget.currency == currency:
        converted = amount
    elif budget_rate and rate_to_usd is not None:
        converted = (amount * rate_to_usd / budget_rate).quantize(_CENT)
    return Price(
        amount=amount,
        currency=currency,
        amount_in_budget_currency=converted,
        fits_budget=converted <= budget.amount if converted is not None else None,
    )


def _requirement_key(requirement: ExamRequirement) -> tuple:
    if requirement.exam == Exam.GPA:
        return requirement.exam, requirement.max_score
    return requirement.exam, requirement.subject


def _option(requirement: ExamRequirement, scores: dict[tuple, Decimal]) -> ExamOption:
    option = ExamOption(
        exam=requirement.exam,
        subject=requirement.subject,
        min_score=requirement.min_score,
        max_score=requirement.max_score,
    )
    if requirement.exam != Exam.GPA:
        option.your_score = scores.get((requirement.exam, requirement.subject))
    return option


def _score_gpa(options: list[ExamOption], gpa: Gpa) -> None:
    exact = [option for option in options if option.max_score == gpa.scale]
    if exact:
        for option in exact:
            option.your_score = gpa.value
        return
    for option in options:
        converted = gpa.value * option.max_score / gpa.scale
        option.your_score = converted.quantize(_CENT, rounding=ROUND_DOWN)
        option.approximate = True


def _status(options: list[ExamOption]) -> GroupStatus:
    scored = [option for option in options if option.your_score is not None]
    if not scored:
        return GroupStatus.MISSING
    if any(option.your_score >= option.min_score for option in scored):
        return GroupStatus.PASSED
    return GroupStatus.FAILED


def _level(score: Decimal, stat: AdmissionStat) -> Chance | None:
    if stat.avg_score is not None and score >= stat.avg_score:
        return Chance.HIGH
    if stat.passing_score is not None and score >= stat.passing_score:
        return Chance.MEDIUM
    if stat.avg_score is None and stat.passing_score is None:
        return None
    return Chance.LOW
