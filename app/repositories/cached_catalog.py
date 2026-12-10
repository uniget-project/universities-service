import json
import uuid
from datetime import datetime
from functools import cache
from typing import Any

from pydantic import TypeAdapter
from pydantic_core import to_json
from sqlalchemy import inspect

from app.abstractions.cache import IUniversityPageCache
from app.abstractions.programs import IProgramRepository
from app.abstractions.universities import IUniversityRepository
from app.models.programs import Program
from app.models.universities import University
from app.schemas.enums import Degree


class CachedUniversityRepository:
    def __init__(
        self, universities: IUniversityRepository, cache: IUniversityPageCache
    ) -> None:
        self._universities = universities
        self._cache = cache

    async def get_published(self, university_id: uuid.UUID) -> University | None:
        cached = await self._cache.get(university_id, "card")
        if cached is not None:
            return _load(University, json.loads(cached))
        university = await self._universities.get_published(university_id)
        if university is not None:
            await self._cache.put(
                university_id, "card", to_json(_dump(university)).decode()
            )
        return university

    async def list_published(
        self,
        *,
        limit: int,
        country: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[University]:
        return await self._universities.list_published(
            limit=limit, country=country, before=before
        )

    async def search_published(self, query: str, *, limit: int) -> list[University]:
        return await self._universities.search_published(query, limit=limit)


class CachedProgramRepository:
    def __init__(self, programs: IProgramRepository, cache: IUniversityPageCache) -> None:
        self._programs = programs
        self._cache = cache

    async def list_by_university(
        self,
        university_id: uuid.UUID,
        *,
        limit: int,
        degree: Degree | None = None,
        language: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[Program]:
        if degree is not None or language is not None or before is not None:
            return await self._programs.list_by_university(
                university_id,
                limit=limit,
                degree=degree,
                language=language,
                before=before,
            )
        view = f"programs:{limit}"
        cached = await self._cache.get(university_id, view)
        if cached is not None:
            return [_load(Program, item) for item in json.loads(cached)]
        programs = await self._programs.list_by_university(university_id, limit=limit)
        await self._cache.put(
            university_id, view, to_json([_dump(item) for item in programs]).decode()
        )
        return programs


@cache
def _columns(model: type) -> list[tuple[str, TypeAdapter]]:
    return [
        (attr.key, TypeAdapter(attr.columns[0].type.python_type | None))
        for attr in inspect(model).column_attrs
        if not attr.deferred
    ]


def _dump(item: Any) -> dict[str, Any]:
    return {key: getattr(item, key) for key, _ in _columns(type(item))}


def _load(model: type, data: dict[str, Any]) -> Any:
    return model(
        **{key: adapter.validate_python(data[key]) for key, adapter in _columns(model)}
    )
