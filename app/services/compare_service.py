import uuid
from dataclasses import dataclass

from app.abstractions.errors import ProgramsNotFoundError
from app.abstractions.matching import (
    Check,
    IProgramChecker,
    IProgramFactsLookup,
    ProgramFacts,
)
from app.schemas.match import CheckRequest


@dataclass
class Comparison(ProgramFacts):
    check: Check | None = None


class CompareService:
    def __init__(self, catalog: IProgramFactsLookup, checker: IProgramChecker) -> None:
        self._catalog = catalog
        self._checker = checker

    async def compare(
        self, program_ids: list[uuid.UUID], profile: CheckRequest | None
    ) -> list[Comparison]:
        found = [await self._catalog.get_facts(program_id) for program_id in program_ids]
        missing = [
            program_id
            for program_id, facts in zip(program_ids, found)
            if facts is None
        ]
        if missing:
            raise ProgramsNotFoundError(
                f"Programs not found: {', '.join(str(item) for item in missing)}"
            )
        return [
            Comparison(
                **vars(facts),
                check=(
                    await self._checker.evaluate(facts, profile)
                    if profile is not None
                    else None
                ),
            )
            for facts in found
        ]
