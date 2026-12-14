import json
import logging
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import razorpay
from .credits import balance, mark_paid
from .models import Payment

logger = logging.getLogger(__name__)


def _packs():
    return [{**p, "paise": int(p["price"]) * 100} for p in settings.TEST_PACKS]


def reconcile(user):
    """Add tests for orders Razorpay says were paid, even if the confirmation never reached us."""
    if not settings.API_CHECKOUT_ENABLED:
        return 0
    since = timezone.now() - timedelta(days=2)
    added = 0
    for payment in Payment.objects.filter(user=user, status=Payment.CREATED, created_at__gte=since)[:5]:
        try:
            found = razorpay.captured_payment_for_order(payment.razorpay_order_id)
        except razorpay.RazorpayError:
            logger.exception("Could not check order %s", payment.razorpay_order_id)
            continue
        if found and found.get("amount") == payment.amount_paise and mark_paid(payment.pk, found["id"]):
            added += payment.tests
    return added


@login_required
def pricing(request):
    added = reconcile(request.user)
    if added:
        messages.success(request, f"Payment received. {added} tests added to your account.")
    return render(
        request,
        "payments/pricing.html",
        {
            "packs": _packs(),
            "balance": balance(request.user),
            "enabled": settings.PAYMENTS_ENABLED,
            "any_button": any(p.get("button_id") for p in _packs()),
            "support_email": settings.SUPPORT_EMAIL,
            "free_tests": settings.FREE_TESTS,
        },
    )


@login_required
@require_POST
def checkout(request):
    if not settings.API_CHECKOUT_ENABLED:
        messages.error(request, "Payments are not switched on yet.")
        return redirect("pricing")
    pack = next((p for p in _packs() if p["key"] == request.POST.get("pack")), None)
    if pack is None:
        return HttpResponseBadRequest("Unknown pack")
    try:
        order = razorpay.create_order(
            pack["paise"],
            receipt=f"u{request.user.pk}-{pack['key']}",
            notes={"user_id": str(request.user.pk), "pack": pack["key"]},
        )
    except razorpay.RazorpayError:
        logger.exception("Could not create Razorpay order")
        messages.error(request, "We couldn't start the payment. Please try again in a minute.")
        return redirect("pricing")

    # The price comes from OUR server settings, never from the browser
    Payment.objects.create(
        user=request.user,
        pack_key=pack["key"],
        tests=pack["tests"],
        amount_paise=pack["paise"],
        razorpay_order_id=order["id"],
    )
    options = {
        "key": settings.RAZORPAY_KEY_ID,
        "amount": pack["paise"],
        "currency": "INR",
        "name": settings.BUSINESS_NAME,
        "description": f"{pack['tests']} IQ tests",
        "order_id": order["id"],
        "prefill": {
            "name": request.user.first_name,
            "email": request.user.email,
            "contact": getattr(getattr(request.user, "profile", None), "phone", "") or "",
        },
        "theme": {"color": "#5b4bff"},
        # Don't let Razorpay remember or show a number saved on this browser from earlier payments
        "remember_customer": False,
    }
    return render(request, "payments/checkout.html", {"pack": pack, "options": options})


@login_required
def verify(request):
    if request.method != "POST":
        # Someone opened this address directly (reload, back button): nothing to confirm here
        added = reconcile(request.user)
        if added:
            messages.success(request, f"Payment received. {added} tests added to your account.")
        else:
            messages.info(request, "If you just paid, your tests will show up in a moment.")
        return redirect("test_intro")
    order_id = request.POST.get("razorpay_order_id", "")
    payment_id = request.POST.get("razorpay_payment_id", "")
    signature = request.POST.get("razorpay_signature", "")
    payment = Payment.objects.filter(user=request.user, razorpay_order_id=order_id).first()
    if payment is None or not razorpay.verify_payment_signature(order_id, payment_id, signature):
        logger.warning("Payment verification failed for order %r user %s", order_id, request.user.pk)
        messages.error(request, "We couldn't confirm that payment. If money was taken, it will be added automatically, or contact support.")
        return redirect("pricing")
    if mark_paid(payment.pk, payment_id):
        messages.success(request, f"Payment received. {payment.tests} tests added to your account.")
    else:
        messages.info(request, "That payment was already added to your account.")
    return redirect("test_intro")


@csrf_exempt
@require_POST
def webhook(request):
    """Razorpay calls this after a payment, so credits arrive even if the user closes the tab."""
    if not razorpay.verify_webhook_signature(request.body, request.headers.get("X-Razorpay-Signature", "")):
        return HttpResponseBadRequest("bad signature")
    try:
        event = json.loads(request.body)
        entity = event["payload"]["payment"]["entity"]
        order_id, payment_id, amount = entity["order_id"], entity["id"], entity["amount"]
    except (ValueError, KeyError, TypeError):
        return HttpResponse("ignored")  # an event type we don't use
    if event.get("event") not in ("payment.captured", "order.paid"):
        return HttpResponse("ignored")
    payment = Payment.objects.filter(razorpay_order_id=order_id).first()
    if payment is None or payment.amount_paise != amount:
        logger.warning("Webhook for unknown order or wrong amount: %r", order_id)
        return HttpResponse("ignored")
    mark_paid(payment.pk, payment_id)
    return HttpResponse("ok")
