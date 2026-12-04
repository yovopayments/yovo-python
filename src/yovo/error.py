from __future__ import annotations

from typing import Any


class YovoError(Exception):
    """Base error for the Yovo Python SDK."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        code: str | None = None,
        body: Any = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.body = body

    def __str__(self) -> str:
        parts = [self.message]
        if self.code:
            parts.append(f"code={self.code}")
        if self.status_code is not None:
            parts.append(f"status={self.status_code}")
        return " ".join(parts)

    def __repr__(self) -> str:
        return (
            f"YovoError({self.message!r}, status_code={self.status_code!r}, "
            f"code={self.code!r})"
        )


class APIError(YovoError):
    """An error returned by the Yovo API."""

    pass


class SignatureVerificationError(YovoError):
    """Webhook signature verification failed."""

    pass


def error_from_response(status_code: int, body: Any) -> APIError:
    message = "Request failed"
    code: str | None = None

    if isinstance(body, dict):
        error = body.get("error")
        if isinstance(error, dict):
            message = str(error.get("message") or message)
            raw_code = error.get("code")
            if raw_code is not None:
                code = str(raw_code)
        elif isinstance(body.get("message"), str):
            message = body["message"]
        if body.get("code") is not None and code is None:
            code = str(body["code"])

    return APIError(message, status_code=status_code, code=code, body=body)