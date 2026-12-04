import httpx

from yovo import Yovo
from yovo.http_client import LIVE_BASE_URL, SANDBOX_BASE_URL


def make_yovo(handler) -> Yovo:
    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url=SANDBOX_BASE_URL)
    return Yovo("sk_test_abc", publishable_key="pk_test_xyz", http_client=client)


def test_default_sandbox_base_from_key():
    yovo = Yovo("sk_test_only")
    assert yovo._requestor.base_url == SANDBOX_BASE_URL


def test_live_base_from_key():
    yovo = Yovo("sk_live_only")
    assert yovo._requestor.base_url == LIVE_BASE_URL


def test_checkout_session_create():
    calls: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        return httpx.Response(200, json={"id": "cs_1", "object": "checkout.session"})

    yovo = make_yovo(handler)
    session = yovo.checkout.sessions.create(
        {"ui_mode": "hosted", "mode": "payment"},
        idempotency_key="order-1",
    )
    assert session["id"] == "cs_1"
    assert calls == [("POST", "/v1/checkout/sessions")]


def test_refund_create_path():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/payments/pay_9/refund"
        return httpx.Response(200, json={"id": "re_1"})

    yovo = make_yovo(handler)
    refund = yovo.refunds.create("pay_9", amount=100, idempotency_key="r1")
    assert refund["id"] == "re_1"


def test_billing_portal_nested_resource():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/billing_portal/sessions"
        return httpx.Response(200, json={"url": "https://billing.yovo.de/s/1"})

    yovo = make_yovo(handler)
    portal = yovo.billing_portal.sessions.create(
        {"customer": "cus_1", "return_url": "https://example.com"}
    )
    assert portal["url"].startswith("https://")


def test_customers_list_query_params():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params.get("limit") == "5"
        assert request.url.params.get("email") == "a@b.c"
        return httpx.Response(200, json={"object": "list", "data": []})

    yovo = make_yovo(handler)
    page = yovo.customers.list(limit=5, email="a@b.c")
    assert page["object"] == "list"


def test_invoice_pdf():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/invoices/inv_2/pdf"
        return httpx.Response(200, content=b"%PDF")

    yovo = make_yovo(handler)
    pdf = yovo.invoices.pdf("inv_2")
    assert pdf.startswith(b"%PDF")