from typing import Any


def page_response(items: list[Any], page: int, size: int, total: int) -> dict[str, Any]:
    total_pages = max(1, (total + size - 1) // size)
    return {
        "content": items,
        "page": page,
        "size": size,
        "totalElements": total,
        "totalPages": total_pages,
        "first": page <= 0,
        "last": page >= total_pages - 1,
    }
