from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class PaymentMethodsResource(APIResource):
    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/payment_methods", params=query)

    def retrieve(self, payment_method_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/payment_methods/{payment_method_id}", params=params)

    def detach(
        self,
        payment_method_id: str,
        *,
        idempotency_key: str | None = None,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/v1/payment_methods/{payment_method_id}/detach",
            idempotency_key=idempotency_key,
        )