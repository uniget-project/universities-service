from dataclasses import dataclass
from typing import Generic, TypeVar

from app.models.mixins import EntityMixin
from app.services._cursor import encode_cursor

Item = TypeVar("Item", bound=EntityMixin)


@dataclass(slots=True)
class Page(Generic[Item]):
    items: list[Item]
    next_cursor: str | None


def cut_page(items: list[Item], limit: int) -> Page[Item]:
    if len(items) <= limit:
        return Page(items=items, next_cursor=None)
    last = items[limit - 1]
    return Page(
        items=items[:limit], next_cursor=encode_cursor(last.created_at, last.id)
    )
