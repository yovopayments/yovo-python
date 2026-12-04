from __future__ import annotations

from typing import TYPE_CHECKING, Any, Mapping

if TYPE_CHECKING:
    from yovo.client import Yovo


class APIResource:
    """Base class for API resource facades."""

    def __init__(self, client: Yovo) -> None:
        self._client = client

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Mapping[str, Any] | dict[str, Any] | None = None,
        idempotency_key: str | None = None,
        expect_json: bool = True,
    ) -> Any:
        return self._client._requestor.request(
            method,
            path,
            params=params,
            json=json,
            idempotency_key=idempotency_key,
            expect_json=expect_json,
        )