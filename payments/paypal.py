"""
Minimal PayPal client (standard library only) for visitors outside India.

Flow: the browser asks us to create an order (we set the price) -> the visitor approves it in the PayPal
window -> the browser sends us the order id -> WE capture the money from the server and check the amount.
Nothing the browser says is trusted, so nobody can unlock a test without paying.
"""
import base64
import json
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings


class PayPalError(Exception):
    pass


def _base():
    return "https://api-m.sandbox.paypal.com" if settings.PAYPAL_MODE == "sandbox" else "https://api-m.paypal.com"


def _call(method, path, *, data=None, headers=None, form=None):
    body = None
    all_headers = dict(headers or {})
    if form is not None:
        body = urllib.parse.urlencode(form).encode()
        all_headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif data is not None:
        body = json.dumps(data).encode()
        all_headers["Content-Type"] = "application/json"
    request = urllib.request.Request(_base() + path, data=body, headers=all_headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode() or "{}")
    except urllib.error.HTTPError as exc:
        raise PayPalError(f"PayPal API error {exc.code}: {exc.read().decode(errors='replace')[:300]}") from exc
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        raise PayPalError(f"Could not reach PayPal: {exc}") from exc


def _access_token():
    basic = base64.b64encode(f"{settings.PAYPAL_CLIENT_ID}:{settings.PAYPAL_CLIENT_SECRET}".encode()).decode()
    data = _call("POST", "/v1/oauth2/token", form={"grant_type": "client_credentials"},
                 headers={"Authorization": f"Basic {basic}", "Accept": "application/json"})
    token = data.get("access_token")
    if not token:
        raise PayPalError("PayPal did not return an access token")
    return token


def create_order(order):
    """Create a PayPal order for a TestOrder and return its JSON (contains the order 'id')."""
    token = _access_token()
    data = _call(
        "POST",
        "/v2/checkout/orders",
        data={
            "intent": "CAPTURE",
            "purchase_units": [
                {
                    "reference_id": str(order.token),
                    "custom_id": str(order.token),
                    "description": "IQ test",
                    "amount": {"currency_code": order.currency, "value": f"{order.amount_minor / 100:.2f}"},
                }
            ],
        },
        headers={"Authorization": f"Bearer {token}", "PayPal-Request-Id": f"create-{order.token}"},
    )
    if not data.get("id"):
        raise PayPalError("PayPal did not return an order id")
    return data


def capture_order(paypal_order_id):
    """Take the money for an approved PayPal order and return the JSON."""
    token = _access_token()
    return _call(
        "POST",
        f"/v2/checkout/orders/{urllib.parse.quote(paypal_order_id, safe='')}/capture",
        data={},
        headers={"Authorization": f"Bearer {token}", "PayPal-Request-Id": f"capture-{paypal_order_id}"},
    )


def completed_capture(data):
    """From a capture response, return (capture_id, amount_minor, currency) if the money was taken, else None."""
    try:
        if data.get("status") != "COMPLETED":
            return None
        capture = data["purchase_units"][0]["payments"]["captures"][0]
        if capture.get("status") != "COMPLETED":
            return None
        amount = capture["amount"]
        return capture["id"], round(float(amount["value"]) * 100), amount["currency_code"]
    except (KeyError, IndexError, TypeError, ValueError):
        return None
