"""
Minimal Razorpay client using only the standard library (no extra package needed).

Flow: create an order on the server -> the browser opens Razorpay Checkout with that
order id -> after payment the browser sends us (order_id, payment_id, signature) ->
we recompute the signature with our secret and only then add credits.
"""
import base64
import hashlib
import hmac
import json
import urllib.error
import urllib.request

from django.conf import settings

API_URL = "https://api.razorpay.com/v1/orders"


class RazorpayError(Exception):
    pass


def create_order(amount_minor, receipt, notes=None, currency="INR"):
    """Create an order on Razorpay (amount in paise or cents) and return its JSON (contains the order 'id')."""
    token = base64.b64encode(f"{settings.RAZORPAY_KEY_ID}:{settings.RAZORPAY_KEY_SECRET}".encode()).decode()
    body = json.dumps(
        {"amount": int(amount_minor), "currency": currency, "receipt": receipt[:40], "notes": notes or {}}
    ).encode()
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Authorization": f"Basic {token}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:300]
        raise RazorpayError(f"Razorpay API error {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise RazorpayError(f"Could not reach Razorpay: {exc}") from exc
    if not data.get("id"):
        raise RazorpayError("Razorpay did not return an order id")
    return data


def _hmac_hex(secret, message):
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def verify_payment_signature(order_id, payment_id, signature):
    """True if the signature sent by the browser was made with our secret."""
    if not (order_id and payment_id and signature and settings.RAZORPAY_KEY_SECRET):
        return False
    expected = _hmac_hex(settings.RAZORPAY_KEY_SECRET, f"{order_id}|{payment_id}".encode())
    return hmac.compare_digest(expected, signature)


def verify_webhook_signature(raw_body, signature):
    """True if a webhook call really comes from Razorpay (signed with the webhook secret)."""
    if not (signature and settings.RAZORPAY_WEBHOOK_SECRET):
        return False
    expected = _hmac_hex(settings.RAZORPAY_WEBHOOK_SECRET, raw_body)
    return hmac.compare_digest(expected, signature)


def captured_payment_for_order(order_id):
    """Ask Razorpay whether an order has a captured payment. Returns its payment dict or None."""
    token = base64.b64encode(f"{settings.RAZORPAY_KEY_ID}:{settings.RAZORPAY_KEY_SECRET}".encode()).decode()
    req = urllib.request.Request(
        f"{API_URL}/{order_id}/payments",
        headers={"Authorization": f"Basic {token}"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        raise RazorpayError(f"Razorpay API error {exc.code}: {exc.read().decode(errors='replace')[:300]}") from exc
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise RazorpayError(f"Could not reach Razorpay: {exc}") from exc
    for item in data.get("items", []):
        if item.get("status") == "captured":
            return item
    return None
