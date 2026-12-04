"""Create a hosted checkout session and print the redirect URL."""

import os

from yovo import Yovo

SECRET = os.environ.get("YOVO_SECRET_KEY", "sk_test_…")

yovo = Yovo(SECRET, publishable_key=os.environ.get("YOVO_PUBLISHABLE_KEY"))

session = yovo.checkout.sessions.create(
    {
        "ui_mode": "hosted",
        "mode": "payment",
        "line_items": [{"price": os.environ.get("YOVO_PRICE_ID", "prod_…"), "quantity": 1}],
        "success_url": "https://example.com/success",
        "cancel_url": "https://example.com/cancel",
    },
    idempotency_key="demo-hosted-1",
)

print(session.get("url"))