from __future__ import annotations

from typing import Any

from yovo.resources import APIResource


class BillingPortal:
    def __init__(self, client) -> None:
        self.sessions = BillingPortalSessionsResource(client)


class BillingPortalSessionsResource(APIResource):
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
            "/v1/billing_portal/sessions",
            json=body,
            idempotency_key=idempotency_key,
        )