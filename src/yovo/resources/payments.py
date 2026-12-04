from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class PaymentsResource(APIResource):
    def retrieve(self, payment_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/payments/{payment_id}", params=params)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/payments", params=query)