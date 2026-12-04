from __future__ import annotations

from typing import Any

from yovo.resources import APIResource


class Checkout:
    def __init__(self, client) -> None:
        self.sessions = CheckoutSessionsResource(client)


class CheckoutSessionsResource(APIResource):
    def create(
        self,
        params: dict[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs}
        return self._request(
            "POST",
            "/v1/checkout/sessions",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, session_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/checkout/sessions/{session_id}", params=params)

    def expire(self, session_id: str, *, idempotency_key: str | None = None) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/v1/checkout/sessions/{session_id}/expire",
            idempotency_key=idempotency_key,
        )