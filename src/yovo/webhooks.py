from __future__ import annotations

import hmac
import json
import time
from hashlib import sha256
from typing import Any

from yovo.error import SignatureVerificationError

DEFAULT_TOLERANCE = 300


def _parse_signature_header(header: str) -> tuple[int, str]:
    parts: dict[str, str] = {}
    for piece in header.split(","):
        piece = piece.strip()
        if not piece:
            continue
        key, _, value = piece.partition("=")
        parts[key.strip()] = value

    timestamp_raw = parts.get("t")
    signature = parts.get("v1")
    if not timestamp_raw or not signature:
        raise SignatureVerificationError(
            "Invalid Yovo-Signature header: expected t= and v1= components."
        )

    try:
        timestamp = int(timestamp_raw)
    except ValueError as exc:
        raise SignatureVerificationError(
            "Invalid Yovo-Signature header: t must be a unix timestamp."
        ) from exc

    return timestamp, signature


def compute_signature(secret: str, timestamp: int, raw_body: bytes | str) -> str:
    if isinstance(raw_body, bytes):
        payload = raw_body.decode("utf-8")
    else:
        payload = raw_body
    signed = f"{timestamp}.{payload}".encode("utf-8")
    return hmac.new(secret.encode("utf-8"), signed, sha256).hexdigest()


def verify_signature(
    raw_body: bytes | str,
    header: str,
    secret: str,
    *,
    tolerance: int = DEFAULT_TOLERANCE,
) -> None:
    timestamp, expected_sig = _parse_signature_header(header)

    now = int(time.time())
    if abs(now - timestamp) > tolerance:
        raise SignatureVerificationError(
            f"Timestamp outside the tolerance zone ({tolerance}s)."
        )

    computed = compute_signature(secret, timestamp, raw_body)
    if not hmac.compare_digest(computed, expected_sig):
        raise SignatureVerificationError("No signatures found matching the expected signature.")


def construct_event(
    payload: bytes | str,
    sig_header: str,
    secret: str,
    *,
    tolerance: int = DEFAULT_TOLERANCE,
) -> dict[str, Any]:
    """Verify a Yovo-Signature header and return the parsed webhook event JSON."""
    if isinstance(payload, str):
        raw_body: bytes | str = payload
    else:
        raw_body = payload

    verify_signature(raw_body, sig_header, secret, tolerance=tolerance)

    if isinstance(raw_body, bytes):
        text = raw_body.decode("utf-8")
    else:
        text = raw_body

    try:
        event = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SignatureVerificationError("Webhook payload is not valid JSON.") from exc

    if not isinstance(event, dict):
        raise SignatureVerificationError("Webhook payload must be a JSON object.")

    return event