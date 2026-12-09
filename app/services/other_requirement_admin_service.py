import uuid
from typing import Any

from app.abstractions.errors import (
    InvalidAmountError,
    OtherRequirementExistsError,
    OtherRequirementNotFoundError,
    ProgramNotFoundError,
)
from app.abstractions.other_requirements import IOtherRequirementEditor
from app.abstractions.programs import IProgramLookup
from app.models.other_requirements import OtherRequirement


class OtherRequirementAdminService:
    def __init__(
        self, programs: IProgramLookup, requirements: IOtherRequirementEditor
    ) -> None:
        self._programs = programs
        self._requirements = requirements

    async def list_all(self, program_id: uuid.UUID) -> list[OtherRequirement]:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._requirements.list_by_program(program_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> OtherRequirement:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        _check_amount(fields["amount"], fields["currency"])
        await self._require_free_slot(
            program_id, tuple(fields[name] for name in _SLOT)
        )
        return await self._requirements.create(program_id, fields)

    async def update(
        self, requirement_id: uuid.UUID, fields: dict[str, Any]
    ) -> OtherRequirement:
        requirement = await self._get(requirement_id)
        _check_amount(
            fields.get("amount", requirement.amount),
            fields.get("currency", requirement.currency),
        )
        slot = tuple(fields.get(name, getattr(requirement, name)) for name in _SLOT)
        if slot != _slot_of(requirement):
            await self._require_free_slot(requirement.program_id, slot)
        return await self._requirements.update(requirement, fields)

    async def delete(self, requirement_id: uuid.UUID) -> None:
        await self._requirements.delete(await self._get(requirement_id))

    async def _get(self, requirement_id: uuid.UUID) -> OtherRequirement:
        requirement = await self._requirements.get(requirement_id)
        if requirement is None:
            raise OtherRequirementNotFoundError("Requirement not found")
        return requirement

    async def _require_free_slot(self, program_id: uuid.UUID, slot: tuple) -> None:
        requirements = await self._requirements.list_by_program(program_id)
        if any(_slot_of(item) == slot for item in requirements):
            raise OtherRequirementExistsError(
                "Requirement for this year, citizenship and kind already exists"
            )


_SLOT = ("academic_year", "citizenship", "kind")


def _slot_of(requirement: OtherRequirement) -> tuple:
    return tuple(getattr(requirement, name) for name in _SLOT)


def _check_amount(amount: Any, currency: Any) -> None:
    if (amount is None) != (currency is None):
        raise InvalidAmountError("amount and currency must be set together")
