from __future__ import annotations

from typing import Any

from yovo.resources import APIResource


class RefundsResource(APIResource):
    def create(
        self,
        payment_id: str,
        params: dict[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs} or None
        return self._request(
            "POST",
            f"/v1/payments/{payment_id}/refund",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, refund_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/refunds/{refund_id}", params=params)