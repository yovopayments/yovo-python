from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class InvoicesResource(APIResource):
    def retrieve(self, invoice_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/invoices/{invoice_id}", params=params)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/invoices", params=query)

    def pay(
        self,
        invoice_id: str,
        params: dict[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs} or None
        return self._request(
            "POST",
            f"/v1/invoices/{invoice_id}/pay",
            json=body,
            idempotency_key=idempotency_key,
        )

    def pdf(self, invoice_id: str) -> bytes:
        return self._request(
            "GET",
            f"/v1/invoices/{invoice_id}/pdf",
            expect_json=False,
        )