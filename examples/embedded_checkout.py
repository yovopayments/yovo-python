"""Create an embedded checkout session and print the client_secret."""

import os

from yovo import Yovo

SECRET = os.environ.get("YOVO_SECRET_KEY", "sk_test_…")

yovo = Yovo(SECRET, publishable_key=os.environ.get("YOVO_PUBLISHABLE_KEY"))

session = yovo.checkout.sessions.create(
    {
        "ui_mode": "embedded",
        "mode": "payment",
        "line_items": [
            {"price": os.environ.get("YOVO_PRICE_ID", "prod_…"), "quantity": 1}
        ],
        "return_url": "https://example.com/return?session_id={CHECKOUT_SESSION_ID}",
    },
    idempotency_key="demo-embedded-1",
)

print(session.get("client_secret"))
print(session.get("return_url"))
