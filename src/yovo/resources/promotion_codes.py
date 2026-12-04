from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class PromotionCodesResource(APIResource):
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
            "/v1/promotion_codes",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, promotion_code_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/promotion_codes/{promotion_code_id}", params=params)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/promotion_codes", params=query)