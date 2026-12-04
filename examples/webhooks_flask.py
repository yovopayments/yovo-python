"""Minimal Flask webhook receiver with Yovo-Signature verification."""

import os

from flask import Flask, request

from yovo import Yovo, SignatureVerificationError

app = Flask(__name__)
yovo = Yovo(os.environ.get("YOVO_SECRET_KEY", "sk_test_…"))
WEBHOOK_SECRET = os.environ["YOVO_WEBHOOK_SECRET"]


@app.post("/webhooks/yovo")
def yovo_webhook():
    sig = request.headers.get("Yovo-Signature")
    try:
        event = yovo.webhooks.construct_event(request.data, sig, WEBHOOK_SECRET)
    except SignatureVerificationError:
        return {"error": "invalid signature"}, 400
    print(event.get("type"), event.get("id"))
    return {"received": True}


if __name__ == "__main__":
    app.run(port=4242)