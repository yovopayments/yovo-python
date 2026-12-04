from __future__ import annotations

import time
from typing import Any, Mapping

import httpx

from yovo.error import APIError, YovoError, error_from_response

DEFAULT_API_VERSION = "2026-11-19"
SANDBOX_BASE_URL = "https://pay-sandbox.yovo.de"
LIVE_BASE_URL = "https://pay.yovo.de"

RETRYABLE_STATUS_CODES = frozenset({409, 429}) | set(range(500, 600))


def infer_base_url(secret_key: str) -> str:
    if secret_key.startswith("sk_test_"):
        return SANDBOX_BASE_URL
    if secret_key.startswith("sk_live_"):
        return LIVE_BASE_URL
    return SANDBOX_BASE_URL


class HTTPClient:
    """Low-level HTTP layer for the Yovo API."""

    def __init__(
        self,
        secret_key: str,
        *,
        publishable_key: str | None = None,
        api_version: str = DEFAULT_API_VERSION,
        base_url: str | None = None,
        timeout: float = 80.0,
        max_network_retries: int = 2,
        http_client: httpx.Client | None = None,
    ) -> None:
        self.secret_key = secret_key
        self.publishable_key = publishable_key
        self.api_version = api_version
        self.base_url = (base_url or infer_base_url(secret_key)).rstrip("/")
        self.timeout = timeout
        self.max_network_retries = max_network_retries
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={"User-Agent": "Yovo/Python"},
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> HTTPClient:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def _build_headers(self, *, idempotency_key: str | None = None) -> dict[str, str]:
        headers = {
            "X-Secret-Key": self.secret_key,
            "Yovo-Version": self.api_version,
            "Accept": "application/json",
        }
        if self.publishable_key:
            headers["X-Publishable-Key"] = self.publishable_key
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        return headers

    def _should_retry(
        self, method: str, status_code: int, *, idempotency_key: str | None
    ) -> bool:
        if status_code not in RETRYABLE_STATUS_CODES:
            return False
        if method.upper() == "GET":
            return True
        if method.upper() == "POST" and idempotency_key:
            return True
        return False

    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Mapping[str, Any] | dict[str, Any] | None = None,
        idempotency_key: str | None = None,
        expect_json: bool = True,
    ) -> Any:
        headers = self._build_headers(idempotency_key=idempotency_key)
        if json is not None:
            headers["Content-Type"] = "application/json"

        method_upper = method.upper()
        attempts = 0
        max_attempts = self.max_network_retries + 1

        while True:
            attempts += 1
            try:
                response = self._client.request(
                    method_upper,
                    path,
                    params=params,
                    json=json,
                    headers=headers,
                )
            except httpx.RequestError as exc:
                if attempts >= max_attempts:
                    raise YovoError(f"Network error communicating with Yovo: {exc}") from exc
                time.sleep(min(2 ** (attempts - 1), 4))
                continue

            if self._should_retry(
                method_upper, response.status_code, idempotency_key=idempotency_key
            ):
                if attempts < max_attempts:
                    time.sleep(min(2 ** (attempts - 1), 4))
                    continue

            if response.status_code >= 400:
                body: Any
                try:
                    body = response.json()
                except Exception:
                    body = response.text
                raise error_from_response(response.status_code, body)

            if not expect_json:
                return response.content

            if response.status_code == 204 or not response.content:
                return None

            try:
                return response.json()
            except Exception as exc:
                raise YovoError(
                    "Received a non-JSON response from the Yovo API.",
                    status_code=response.status_code,
                ) from exc