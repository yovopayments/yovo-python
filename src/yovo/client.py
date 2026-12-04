from __future__ import annotations

import httpx

from yovo.http_client import DEFAULT_API_VERSION, HTTPClient
from yovo.resources.billing_portal import BillingPortal
from yovo.resources.checkout import Checkout
from yovo.resources.customers import CustomersResource
from yovo.resources.invoices import InvoicesResource
from yovo.resources.payment_methods import PaymentMethodsResource
from yovo.resources.payments import PaymentsResource
from yovo.resources.products import ProductsResource
from yovo.resources.promotion_codes import PromotionCodesResource
from yovo.resources.refunds import RefundsResource
from yovo.resources.subscriptions import SubscriptionsResource
from yovo.resources.webhook_endpoints import WebhookEndpointsResource
from yovo.webhooks import construct_event


class WebhooksFacade:
    """Local webhook helpers (no HTTP calls)."""

    @staticmethod
    def construct_event(payload, sig_header, secret, *, tolerance=300):
        return construct_event(payload, sig_header, secret, tolerance=tolerance)


class Yovo:
    """Yovo API client."""

    def __init__(
        self,
        secret_key: str,
        *,
        publishable_key: str | None = None,
        api_version: str = DEFAULT_API_VERSION,
        # Tests / local only — host normally follows the secret key.
        api_base: str | None = None,
        base_url: str | None = None,
        timeout: float = 80.0,
        max_network_retries: int = 2,
        http_client: httpx.Client | None = None,
    ) -> None:
        resolved_base = api_base or base_url
        self._requestor = HTTPClient(
            secret_key,
            publishable_key=publishable_key,
            api_version=api_version,
            base_url=resolved_base,
            timeout=timeout,
            max_network_retries=max_network_retries,
            http_client=http_client,
        )

        self.checkout = Checkout(self)
        self.customers = CustomersResource(self)
        self.products = ProductsResource(self)
        self.subscriptions = SubscriptionsResource(self)
        self.payments = PaymentsResource(self)
        self.invoices = InvoicesResource(self)
        self.payment_methods = PaymentMethodsResource(self)
        self.refunds = RefundsResource(self)
        self.billing_portal = BillingPortal(self)
        self.webhook_endpoints = WebhookEndpointsResource(self)
        self.promotion_codes = PromotionCodesResource(self)
        self.webhooks = WebhooksFacade()

    def close(self) -> None:
        self._requestor.close()

    def __enter__(self) -> Yovo:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()