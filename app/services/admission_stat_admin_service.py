import uuid
from typing import Any

from app.abstractions.admission_stats import IAdmissionStatEditor
from app.abstractions.errors import (
    AdmissionStatExistsError,
    AdmissionStatNotFoundError,
    InvalidCountError,
    InvalidScoreError,
    ProgramNotFoundError,
)
from app.abstractions.programs import IProgramLookup
from app.models.admission_stats import AdmissionStat


class AdmissionStatAdminService:
    def __init__(self, programs: IProgramLookup, stats: IAdmissionStatEditor) -> None:
        self._programs = programs
        self._stats = stats

    async def list_all(self, program_id: uuid.UUID) -> list[AdmissionStat]:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._stats.list_by_program(program_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> AdmissionStat:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        _check(fields)
        await self._require_free_slot(program_id, tuple(fields[name] for name in _SLOT))
        return await self._stats.create(program_id, fields)

    async def update(self, stat_id: uuid.UUID, fields: dict[str, Any]) -> AdmissionStat:
        stat = await self._get(stat_id)
        _check({name: fields.get(name, getattr(stat, name)) for name in _CHECKED})
        slot = tuple(fields.get(name, getattr(stat, name)) for name in _SLOT)
        if slot != _slot_of(stat):
            await self._require_free_slot(stat.program_id, slot)
        return await self._stats.update(stat, fields)

    async def delete(self, stat_id: uuid.UUID) -> None:
        await self._stats.delete(await self._get(stat_id))

    async def _get(self, stat_id: uuid.UUID) -> AdmissionStat:
        stat = await self._stats.get(stat_id)
        if stat is None:
            raise AdmissionStatNotFoundError("Admission stat not found")
        return stat

    async def _require_free_slot(self, program_id: uuid.UUID, slot: tuple) -> None:
        stats = await self._stats.list_by_program(program_id)
        if any(_slot_of(item) == slot for item in stats):
            raise AdmissionStatExistsError(
                "Stat for this year, citizenship and exam already exists"
            )


_SLOT = ("academic_year", "citizenship", "exam")
_CHECKED = ("max_score", "passing_score", "avg_score", "applicants", "admitted")


def _slot_of(stat: AdmissionStat) -> tuple:
    return tuple(getattr(stat, name) for name in _SLOT)


def _check(fields: dict[str, Any]) -> None:
    for name in ("passing_score", "avg_score"):
        if fields[name] is not None and fields[name] > fields["max_score"]:
            raise InvalidScoreError(f"{name} must not exceed max_score")
    if (
        fields["admitted"] is not None
        and fields["applicants"] is not None
        and fields["admitted"] > fields["applicants"]
    ):
        raise InvalidCountError("admitted must not exceed applicants")
