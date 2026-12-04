import json
import time
import hmac

import pytest

from yovo.error import SignatureVerificationError
from yovo.webhooks import construct_event, compute_signature


SECRET = "whsec_test_secret"


def _sign(payload: str, secret: str = SECRET, timestamp: int | None = None) -> str:
    ts = timestamp if timestamp is not None else int(time.time())
    sig = compute_signature(secret, ts, payload)
    return f"t={ts},v1={sig}"


def test_construct_event_valid():
    body = json.dumps({"id": "evt_123", "type": "payment.succeeded"})
    header = _sign(body)
    event = construct_event(body, header, SECRET)
    assert event["id"] == "evt_123"
    assert event["type"] == "payment.succeeded"


def test_construct_event_bytes_body():
    body = b'{"id":"evt_bytes","type":"ping"}'
    header = _sign(body.decode("utf-8"))
    event = construct_event(body, header, SECRET)
    assert event["id"] == "evt_bytes"


def test_construct_event_wrong_secret():
    body = '{"id":"evt_1"}'
    header = _sign(body)
    with pytest.raises(SignatureVerificationError):
        construct_event(body, header, "whsec_other")


def test_construct_event_stale_timestamp():
    body = '{"id":"evt_1"}'
    old_ts = int(time.time()) - 400
    header = _sign(body, timestamp=old_ts)
    with pytest.raises(SignatureVerificationError):
        construct_event(body, header, SECRET, tolerance=300)


def test_construct_event_invalid_json():
    body = "not-json"
    header = _sign(body)
    with pytest.raises(SignatureVerificationError):
        construct_event(body, header, SECRET)


def test_compare_digest_used(monkeypatch):
    body = '{"id":"evt_1"}'
    header = _sign(body)

    calls = []
    real_compare = hmac.compare_digest

    def spy(a, b):
        calls.append((a, b))
        return real_compare(a, b)

    monkeypatch.setattr(hmac, "compare_digest", spy)
    construct_event(body, header, SECRET)
    assert len(calls) == 1
    assert calls[0][0] == calls[0][1] or isinstance(calls[0][0], str)