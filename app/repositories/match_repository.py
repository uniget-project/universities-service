import uuid

from sqlalchemy import case, exists, func, or_, select, true
from sqlalchemy.ext.asyncio import AsyncSession

from app.abstractions.matching import Candidate, MatchCriteria, ProgramFacts
from app.models.admission_stats import AdmissionStat
from app.models.deadlines import Deadline
from app.models.exam_requirements import ExamRequirement
from app.models.exchange_rates import ExchangeRate
from app.models.other_requirements import OtherRequirement
from app.models.programs import Program
from app.models.scholarships import Scholarship
from app.models.tuition import Tuition
from app.models.universities import University
from app.schemas.enums import Citizenship, DeadlineKind, UniversityStatus


class MatchRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def candidates(self, criteria: MatchCriteria) -> list[Candidate]:
        category = case(
            (University.country == criteria.domestic_country, Citizenship.DOMESTIC.value),
            (University.country.in_(criteria.cis_countries), Citizenship.CIS.value),
            else_=Citizenship.INTERNATIONAL.value,
        )
        tuition = (
            select(Tuition.amount_per_year, Tuition.currency)
            .where(Tuition.program_id == Program.id, Tuition.citizenship == category)
            .order_by(Tuition.academic_year.desc())
            .limit(1)
            .lateral()
        )
        deadline = (
            select(Deadline.due_on)
            .where(
                Deadline.program_id == Program.id,
                Deadline.kind == DeadlineKind.APPLICATION_CLOSE,
                or_(Deadline.citizenship == category, Deadline.citizenship.is_(None)),
            )
            .order_by(Deadline.academic_year.desc(), Deadline.citizenship.is_(None))
            .limit(1)
            .lateral()
        )
        scholarships = exists().where(
            Scholarship.program_id == Program.id,
            or_(Scholarship.citizenship == category, Scholarship.citizenship.is_(None)),
        )
        stmt = (
            select(
                University,
                Program,
                category.label("category"),
                tuition.c.amount_per_year,
                tuition.c.currency,
                ExchangeRate.rate_to_usd,
                deadline.c.due_on,
                scholarships.label("has_scholarships"),
            )
            .join(Program, Program.university_id == University.id)
            .outerjoin(tuition, true())
            .outerjoin(ExchangeRate, ExchangeRate.currency == tuition.c.currency)
            .outerjoin(deadline, true())
            .where(
                University.status == UniversityStatus.PUBLISHED,
                Program.degree == criteria.degree,
                or_(deadline.c.due_on.is_(None), deadline.c.due_on >= func.current_date()),
            )
            .order_by(Program.id)
        )
        if criteria.fields:
            stmt = stmt.where(Program.field.in_(criteria.fields))
        if criteria.languages:
            stmt = stmt.where(Program.language.in_(criteria.languages))
        if criteria.countries:
            stmt = stmt.where(University.country.in_(criteria.countries))
        if criteria.budget_usd is not None:
            stmt = stmt.where(
                or_(
                    tuition.c.amount_per_year.is_(None),
                    ExchangeRate.rate_to_usd.is_(None),
                    tuition.c.amount_per_year * ExchangeRate.rate_to_usd
                    <= criteria.budget_usd,
                )
            )
        result = await self._session.execute(stmt)
        return [
            Candidate(
                university=row.University,
                program=row.Program,
                category=row.category,
                amount=row.amount_per_year,
                currency=row.currency,
                rate_to_usd=row.rate_to_usd,
                application_close=row.due_on,
                has_scholarships=row.has_scholarships,
            )
            for row in result
        ]

    async def exam_requirements(
        self, program_ids: list[uuid.UUID]
    ) -> list[ExamRequirement]:
        result = await self._session.execute(
            select(ExamRequirement).where(ExamRequirement.program_id.in_(program_ids))
        )
        return list(result.scalars().all())

    async def admission_stats(self, program_ids: list[uuid.UUID]) -> list[AdmissionStat]:
        result = await self._session.execute(
            select(AdmissionStat).where(AdmissionStat.program_id.in_(program_ids))
        )
        return list(result.scalars().all())

    async def get_facts(self, program_id: uuid.UUID) -> ProgramFacts | None:
        result = await self._session.execute(
            select(University, Program, func.current_date().label("today"))
            .join(Program, Program.university_id == University.id)
            .where(
                Program.id == program_id,
                University.status == UniversityStatus.PUBLISHED,
            )
        )
        row = result.one_or_none()
        if row is None:
            return None
        return ProgramFacts(
            university=row.University,
            program=row.Program,
            tuition=await self._by_program(Tuition, program_id),
            exam_requirements=await self._by_program(ExamRequirement, program_id),
            admission_stats=await self._by_program(AdmissionStat, program_id),
            other_requirements=await self._by_program(OtherRequirement, program_id),
            scholarships=await self._by_program(Scholarship, program_id),
            deadlines=await self._by_program(Deadline, program_id),
            today=row.today,
        )

    async def _by_program(self, model: type, program_id: uuid.UUID) -> list:
        result = await self._session.execute(
            select(model).where(model.program_id == program_id).order_by(model.created_at)
        )
        return list(result.scalars().all())
