"""Creating and settling paid tests (see TestOrder)."""
import logging
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.utils import timezone

from iqtest import emailer

from .models import TestOrder

logger = logging.getLogger(__name__)


def price_for(region):
    """Provider, currency and price for a region ('IN' or 'INTL'). The price is set here, on the server."""
    if region == "IN":
        return {
            "provider": TestOrder.RAZORPAY,
            "currency": "INR",
            "amount_minor": int(settings.PRICE_INR) * 100,
            "display": f"\u20b9{int(settings.PRICE_INR)}",
        }
    usd = Decimal(str(settings.PRICE_USD))
    return {
        "provider": TestOrder.PAYPAL if settings.INTERNATIONAL_PROVIDER == "paypal" else TestOrder.RAZORPAY,
        "currency": "USD",
        "amount_minor": int(usd * 100),
        "display": f"${usd:.2f}",
    }


def provider_ready(provider):
    """Whether the keys for this payment provider are set up."""
    if provider == TestOrder.RAZORPAY:
        return settings.API_CHECKOUT_ENABLED
    return settings.PAYPAL_ENABLED


def create_order(email, phone, price):
    return TestOrder.objects.create(
        email=email.strip().lower(),
        phone=phone,
        provider=price["provider"],
        currency=price["currency"],
        amount_minor=price["amount_minor"],
    )


def start_url(order):
    return settings.SITE_URL + reverse("start_test", args=[order.token])


def result_url(order):
    return settings.SITE_URL + reverse("result", args=[order.token])


@transaction.atomic
def _flip_to_paid(order_pk, payment_id):
    order = TestOrder.objects.select_for_update().get(pk=order_pk)
    if order.status == TestOrder.PAID:
        return False
    order.status = TestOrder.PAID
    order.provider_payment_id = payment_id or ""
    order.paid_at = timezone.now()
    order.save(update_fields=["status", "provider_payment_id", "paid_at"])
    return True


def mark_paid(order_pk, payment_id):
    """
    Mark an order paid. Safe to call many times (browser confirmation, webhook, recovery): only the
    first call changes anything, returns True, and emails the test link.
    """
    if not _flip_to_paid(order_pk, payment_id):
        return False
    order = TestOrder.objects.get(pk=order_pk)
    send_start_email(order)
    return True


def send_start_email(order):
    try:
        subject, text, html = emailer.build_payment_email(order, start_url(order))
        emailer.send_message(order.email, subject, text, html)
    except Exception:  # the visitor can still start the test from the page; never fail a payment over email
        logger.exception("Could not email the test link for order %s", order.pk)
