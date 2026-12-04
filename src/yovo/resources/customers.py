from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class CustomersResource(APIResource):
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
            "/v1/customers",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, customer_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/customers/{customer_id}", params=params)

    def update(
        self,
        customer_id: str,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs}
        return self._request("PATCH", f"/v1/customers/{customer_id}", json=body)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/customers", params=query)