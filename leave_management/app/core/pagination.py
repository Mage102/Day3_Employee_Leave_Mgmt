from __future__ import annotations

from math import ceil

from fastapi import Query

from app.core.config import get_settings


class PaginationParams:
    def __init__(self, page: int, size: int) -> None:
        self.page = page
        self.size = size

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


def pagination_params(
    page: int = Query(1, ge=1),
    size: int | None = Query(None, ge=1),
) -> PaginationParams:
    settings = get_settings()
    resolved_size = size or settings.default_page_size
    return PaginationParams(page=page, size=min(resolved_size, settings.max_page_size))


def build_page(*, items: list, total: int, page: int, size: int) -> dict:
    total_pages = ceil(total / size) if total else 0
    return {
        "items": items,
        "page": page,
        "size": size,
        "total": total,
        "total_pages": total_pages,
    }
