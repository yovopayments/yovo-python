from __future__ import annotations

from typing import Any, Mapping


def drop_none(params: Mapping[str, Any] | None) -> dict[str, Any]:
    """Remove keys whose value is None (useful for query strings)."""
    if not params:
        return {}
    return {k: v for k, v in params.items() if v is not None}