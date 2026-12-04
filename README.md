# Yovo Python SDK

Official Python client for the [Yovo](https://yovo.de) payments API. Stripe-style resource facades over `/v1` with typed errors, idempotency headers, automatic retries, and webhook signature verification.

## Requirements

- Python 3.10+
- `httpx`

## Install

```bash
pip install yovo
```

Development install:

```bash
pip install -e ".[dev]"
```

## Quickstart

```python
from yovo import Yovo

yovo = Yovo("sk_test_…", publishable_key="pk_test_…")

session = yovo.checkout.sessions.create(
    {
        "ui_mode": "hosted",
        "mode": "payment",
        "line_items": [{"price": "prod_…", "quantity": 1}],
        "success_url": "https://example.com/success",
        "cancel_url": "https://example.com/cancel",
    },
    idempotency_key="order-123",
)

print(session["url"])
```

## Configuration

| Option | Description |
|--------|-------------|
| `publishable_key` | Optional `pk_test_` / `pk_live_` for `X-Publishable-Key` |
| `api_version` | `Yovo-Version` header (default `2026-11-19`) |
| `timeout` | Request timeout in seconds |
| `max_network_retries` | Retries on transient failures |

The API host follows the secret key: `sk_test_` → sandbox, `sk_live_` → live.

## Webhooks

Verify inbound webhook deliveries with the raw request body (not re-serialized JSON):

```python
event = yovo.webhooks.construct_event(payload_bytes, request.headers["Yovo-Signature"], "whsec_…")
```

## Resources

- `checkout.sessions` — create, retrieve, expire
- `customers` — create, retrieve, update, list
- `products` — create, retrieve, list
- `subscriptions` — create, retrieve, list, update, cancel, pause, resume
- `payments` — retrieve, list
- `invoices` — retrieve, list, pay, pdf
- `payment_methods` — list, retrieve, detach
- `refunds` — create, retrieve
- `billing_portal.sessions` — create
- `webhook_endpoints` — create, retrieve, update, list, delete
- `promotion_codes` — create, retrieve, list
- `webhooks.construct_event` — local signature verification

## License

MIT