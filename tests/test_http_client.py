import httpx
import pytest

from yovo.error import APIError, YovoError
from yovo.http_client import HTTPClient, LIVE_BASE_URL, SANDBOX_BASE_URL, infer_base_url


def test_infer_base_url():
    assert infer_base_url("sk_test_abc") == SANDBOX_BASE_URL
    assert infer_base_url("sk_live_abc") == LIVE_BASE_URL


def test_request_headers_and_paths():
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={"ok": True})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient(
        "sk_test_x",
        publishable_key="pk_test_y",
        api_version="2026-11-19",
        http_client=client,
    )

    result = http.request(
        "POST",
        "/v1/checkout/sessions",
        json={"mode": "payment"},
        idempotency_key="idem-1",
    )
    assert result == {"ok": True}
    assert len(captured) == 1
    req = captured[0]
    assert req.headers["X-Secret-Key"] == "sk_test_x"
    assert req.headers["X-Publishable-Key"] == "pk_test_y"
    assert req.headers["Yovo-Version"] == "2026-11-19"
    assert req.headers["Idempotency-Key"] == "idem-1"
    assert req.url.path == "/v1/checkout/sessions"


def test_no_idempotency_header_when_unset():
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client)
    http.request("POST", "/v1/customers", json={"email": "a@b.c"})
    assert "Idempotency-Key" not in captured[0].headers


def test_publishable_key_optional():
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json={})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client)
    http.request("GET", "/v1/products")
    assert "X-Publishable-Key" not in captured[0].headers


def test_api_error_parsing():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400,
            json={"error": {"message": "Bad param", "code": "invalid_request"}},
        )

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client)

    with pytest.raises(APIError) as exc:
        http.request("GET", "/v1/payments/pay_1")
    err = exc.value
    assert err.status_code == 400
    assert err.code == "invalid_request"
    assert err.message == "Bad param"


def test_get_retries_on_503():
    attempts = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["n"] += 1
        if attempts["n"] == 1:
            return httpx.Response(503, text="unavailable")
        return httpx.Response(200, json={"id": "pay_1"})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client, max_network_retries=2)
    data = http.request("GET", "/v1/payments/pay_1")
    assert data["id"] == "pay_1"
    assert attempts["n"] == 2


def test_post_no_retry_without_idempotency():
    attempts = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["n"] += 1
        return httpx.Response(503, text="unavailable")

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client, max_network_retries=2)

    with pytest.raises(YovoError):
        http.request("POST", "/v1/customers", json={"email": "x@y.z"})
    assert attempts["n"] == 1


def test_post_retries_with_idempotency():
    attempts = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        attempts["n"] += 1
        if attempts["n"] == 1:
            return httpx.Response(429, text="rate limited")
        return httpx.Response(200, json={"id": "cus_1"})

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client, max_network_retries=2)
    data = http.request(
        "POST",
        "/v1/customers",
        json={"email": "x@y.z"},
        idempotency_key="k1",
    )
    assert data["id"] == "cus_1"
    assert attempts["n"] == 2


def test_pdf_returns_bytes():
    pdf_bytes = b"%PDF-1.4 fake"

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=pdf_bytes)

    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    http = HTTPClient("sk_test_x", http_client=client)
    out = http.request("GET", "/v1/invoices/inv_1/pdf", expect_json=False)
    assert out == pdf_bytes