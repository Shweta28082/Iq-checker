import json
import logging

from django.conf import settings
from django.contrib import messages
from django.http import HttpResponse, HttpResponseBadRequest, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from . import geo, orders, paypal, razorpay
from .forms import PayForm
from .models import TestOrder

logger = logging.getLogger(__name__)


def pay(request):
    """Ask for email and phone, then open the payment for this visitor's country."""
    region = geo.region(request)
    price = orders.price_for(region)
    ready = orders.provider_ready(price["provider"])
    form = PayForm(request.POST or None)
    if region == "IN" and settings.INDIA_PAYMENT == "button":
        context = {"price": price, "button_mode": True, "region": region, "form": form}
        if request.method == "POST" and form.is_valid():
            # Remember who is paying; the webhook matches the button payment to this order by email.
            context["button_order"] = orders.create_order(form.cleaned_data["email"], form.cleaned_data["phone"], price)
        return render(request, "payments/pay.html", context)

    if request.method == "POST" and ready and form.is_valid():
        order = orders.create_order(form.cleaned_data["email"], form.cleaned_data["phone"], price)
        if order.provider == TestOrder.PAYPAL:
            return render(
                request,
                "payments/paypal.html",
                {"order": order, "price": price, "client_id": settings.PAYPAL_CLIENT_ID},
            )
        try:
            created = razorpay.create_order(
                order.amount_minor,
                receipt=str(order.token),
                notes={"token": str(order.token)},
                currency=order.currency,
            )
        except razorpay.RazorpayError:
            logger.exception("Could not create Razorpay order")
            order.delete()
            messages.error(request, "We couldn't start the payment. Please try again in a minute.")
        else:
            order.provider_order_id = created["id"]
            order.save(update_fields=["provider_order_id"])
            options = {
                "key": settings.RAZORPAY_KEY_ID,
                "amount": order.amount_minor,
                "currency": order.currency,
                "name": settings.BUSINESS_NAME,
                "description": "IQ test",
                "order_id": created["id"],
                "prefill": {"email": order.email, "contact": order.phone},
                "theme": {"color": "#5b4bff"},
                "remember_customer": False,
            }
            return render(request, "payments/checkout.html", {"order": order, "price": price, "options": options})

    return render(request, "payments/pay.html", {"form": form, "price": price, "ready": ready, "region": region})


def _reconcile(order):
    """If Razorpay says this order was paid but the confirmation never reached us, settle it now."""
    if order.status == TestOrder.PAID or order.provider != TestOrder.RAZORPAY or not order.provider_order_id:
        return
    if not settings.API_CHECKOUT_ENABLED:
        return
    try:
        found = razorpay.captured_payment_for_order(order.provider_order_id)
    except razorpay.RazorpayError:
        logger.exception("Could not check order %s", order.provider_order_id)
        return
    if found and found.get("amount") == order.amount_minor and found.get("currency", "INR") == order.currency:
        orders.mark_paid(order.pk, found["id"])
        order.refresh_from_db()


def order_status(request, token):
    """Where visitors land when we aren't sure yet whether they paid."""
    order = get_object_or_404(TestOrder, token=token)
    _reconcile(order)
    if order.status == TestOrder.PAID:
        return redirect("start_test", token=order.token)
    return render(request, "payments/status.html", {"order": order, "support_email": settings.SUPPORT_EMAIL})


@require_POST
def razorpay_confirm(request):
    """The browser tells us Razorpay took the payment; we check the signature before believing it."""
    order_id = request.POST.get("razorpay_order_id", "")
    payment_id = request.POST.get("razorpay_payment_id", "")
    signature = request.POST.get("razorpay_signature", "")
    order = TestOrder.objects.filter(provider=TestOrder.RAZORPAY, provider_order_id=order_id).first()
    if order is None:
        messages.error(request, "We couldn't find that payment. If money was taken, contact support.")
        return redirect("pay")
    if not razorpay.verify_payment_signature(order_id, payment_id, signature):
        logger.warning("Payment verification failed for order %r", order_id)
        return redirect("order_status", token=order.token)  # asks Razorpay directly before giving up
    orders.mark_paid(order.pk, payment_id)
    return redirect("start_test", token=order.token)


def _json_error(message, status=400):
    return JsonResponse({"error": message}, status=status)


@require_POST
def paypal_create(request, token):
    """Create the PayPal order for this test (the price comes from our server)."""
    order = get_object_or_404(TestOrder, token=token, provider=TestOrder.PAYPAL)
    if order.status == TestOrder.PAID:
        return _json_error("This test is already paid.")
    if not settings.PAYPAL_ENABLED:
        return _json_error("PayPal is not set up yet.", 503)
    if order.provider_order_id:
        return JsonResponse({"id": order.provider_order_id})
    try:
        created = paypal.create_order(order)
    except paypal.PayPalError:
        logger.exception("Could not create PayPal order")
        return _json_error("We couldn't start the payment. Please try again in a minute.", 502)
    order.provider_order_id = created["id"]
    order.save(update_fields=["provider_order_id"])
    return JsonResponse({"id": created["id"]})


@require_POST
def paypal_capture(request, token):
    """Take the money, check the amount, and unlock the test. Nothing from the browser is trusted."""
    order = get_object_or_404(TestOrder, token=token, provider=TestOrder.PAYPAL)
    if order.status == TestOrder.PAID:
        return JsonResponse({"redirect": reverse("start_test", args=[order.token])})
    if not order.provider_order_id or request.POST.get("order_id") != order.provider_order_id:
        return _json_error("This payment does not match your order.")
    try:
        data = paypal.capture_order(order.provider_order_id)
    except paypal.PayPalError:
        logger.exception("Could not capture PayPal order %s", order.provider_order_id)
        return _json_error("We couldn't confirm the payment. If money was taken, we will email your test link.", 502)
    done = paypal.completed_capture(data)
    if done is None or done[1] != order.amount_minor or done[2] != order.currency:
        logger.warning("PayPal capture not completed or wrong amount for order %s: %r", order.provider_order_id, done)
        return _json_error("The payment was not completed.")
    orders.mark_paid(order.pk, done[0])
    return JsonResponse({"redirect": reverse("start_test", args=[order.token])})


@csrf_exempt
@require_POST
def webhook(request):
    """Razorpay calls this after a payment, so the test link arrives even if the visitor closes the tab."""
    if not razorpay.verify_webhook_signature(request.body, request.headers.get("X-Razorpay-Signature", "")):
        return HttpResponseBadRequest("bad signature")
    try:
        event = json.loads(request.body)
        entity = event["payload"]["payment"]["entity"]
        payment_id, amount = entity["id"], entity["amount"]
        order_id = entity.get("order_id") or payment_id
    except (ValueError, KeyError, TypeError):
        return HttpResponse("ignored")  # an event type we don't use
    if event.get("event") not in ("payment.captured", "order.paid"):
        return HttpResponse("ignored")
    order = TestOrder.objects.filter(provider=TestOrder.RAZORPAY, provider_order_id=order_id).first()
    if order is None:
        order = _order_for_button_payment(entity, order_id, amount)
    if order is None or order.amount_minor != amount:
        logger.warning("Webhook for unknown order or wrong amount: %r", order_id)
        return HttpResponse("ignored")
    orders.mark_paid(order.pk, payment_id)
    return HttpResponse("ok")


def _order_for_button_payment(entity, order_id, amount):
    """
    A payment made with the hosted Razorpay payment button has no order id of ours. If it is a captured
    INR payment for exactly the test price and carries the buyer's email, settle the order this buyer
    started on our pay page (same email), or else create a paid order from the payment itself.
    """
    email = (entity.get("email") or "").strip()
    if (
        entity.get("currency") != "INR"
        or amount != settings.PRICE_INR * 100
        or "@" not in email
        or entity.get("status") not in (None, "captured")
    ):
        return None
    pending = (
        TestOrder.objects.filter(
            provider=TestOrder.RAZORPAY,
            status=TestOrder.CREATED,
            email__iexact=email,
            amount_minor=amount,
            currency="INR",
            provider_order_id__isnull=True,
        )
        .order_by("-created_at")
        .first()
    )
    if pending is not None:
        pending.provider_order_id = order_id
        pending.save(update_fields=["provider_order_id"])
        return pending
    order, _ = TestOrder.objects.get_or_create(
        provider=TestOrder.RAZORPAY,
        provider_order_id=order_id,
        defaults={
            "email": email,
            "phone": (entity.get("contact") or "").strip()[:20],
            "currency": "INR",
            "amount_minor": amount,
        },
    )
    return order
