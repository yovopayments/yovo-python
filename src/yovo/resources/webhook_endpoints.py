from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class WebhookEndpointsResource(APIResource):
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
            "/v1/webhook_endpoints",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, endpoint_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/webhook_endpoints/{endpoint_id}", params=params)

    def update(
        self,
        endpoint_id: str,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs}
        return self._request("PATCH", f"/v1/webhook_endpoints/{endpoint_id}", json=body)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/webhook_endpoints", params=query)

    def delete(self, endpoint_id: str) -> dict[str, Any] | None:
        return self._request("DELETE", f"/v1/webhook_endpoints/{endpoint_id}")