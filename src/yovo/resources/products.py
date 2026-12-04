from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class ProductsResource(APIResource):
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
            "/v1/products",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, product_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/products/{product_id}", params=params)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/products", params=query)