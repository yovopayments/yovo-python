from __future__ import annotations

from typing import Any

from yovo.resources import APIResource
from yovo.util import drop_none


class SubscriptionsResource(APIResource):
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
            "/v1/subscriptions",
            json=body,
            idempotency_key=idempotency_key,
        )

    def retrieve(self, subscription_id: str, **params: Any) -> dict[str, Any]:
        return self._request("GET", f"/v1/subscriptions/{subscription_id}", params=params)

    def list(self, params: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        query = drop_none({**(params or {}), **kwargs})
        return self._request("GET", "/v1/subscriptions", params=query)

    def update(
        self,
        subscription_id: str,
        params: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs}
        return self._request("PATCH", f"/v1/subscriptions/{subscription_id}", json=body)

    def cancel(
        self,
        subscription_id: str,
        params: dict[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs} or None
        return self._request(
            "POST",
            f"/v1/subscriptions/{subscription_id}/cancel",
            json=body,
            idempotency_key=idempotency_key,
        )

    def pause(
        self,
        subscription_id: str,
        params: dict[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs} or None
        return self._request(
            "POST",
            f"/v1/subscriptions/{subscription_id}/pause",
            json=body,
            idempotency_key=idempotency_key,
        )

    def resume(
        self,
        subscription_id: str,
        params: dict[str, Any] | None = None,
        *,
        idempotency_key: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        body = {**(params or {}), **kwargs} or None
        return self._request(
            "POST",
            f"/v1/subscriptions/{subscription_id}/resume",
            json=body,
            idempotency_key=idempotency_key,
        )