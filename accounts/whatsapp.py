"""
Send OTP codes over WhatsApp.

Pick a provider with the WHATSAPP_PROVIDER environment variable:

  console  – (default) doesn't send anything; prints the code in the server log.
             Good for local development.
  twilio   – Twilio WhatsApp API. Easiest to start with the free Twilio Sandbox.
  meta     – Meta (Facebook) WhatsApp Cloud API with an approved
             "Authentication" message template (copy-code button).

Uses only Python's standard library, so no extra packages are needed.
"""
import base64
import json
import logging
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 10


class WhatsAppError(Exception):
    pass


def send_otp(phone, code):
    """Send `code` to `phone` (E.164, e.g. '+919876543210') using the configured provider."""
    provider = settings.WHATSAPP_PROVIDER
    if provider == "twilio":
        _send_twilio(phone, code)
    elif provider == "meta":
        _send_meta(phone, code)
    elif provider == "console":
        logger.warning("[WhatsApp OTP – console mode] code for %s is %s", phone, code)
    else:
        raise WhatsAppError(f"Unknown WHATSAPP_PROVIDER '{provider}'. Use console, twilio or meta.")


def otp_message_text(code):
    minutes = settings.OTP_EXPIRY_SECONDS // 60
    return (
        f"Your IQ Checker verification code is {code}. "
        f"It expires in {minutes} minutes. Do not share this code with anyone."
    )


# ---------------------------------------------------------------- helpers

def _post(url, body, headers):
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        logger.error("WhatsApp API error %s: %s", exc.code, detail)
        raise WhatsAppError(f"WhatsApp API returned HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        logger.error("WhatsApp API unreachable: %s", exc)
        raise WhatsAppError("Couldn't reach the WhatsApp API") from exc


def _require(*names):
    missing = [n for n in names if not getattr(settings, n, "")]
    if missing:
        raise WhatsAppError("Missing settings: " + ", ".join(missing))


# ---------------------------------------------------------------- Twilio

def build_twilio_request(phone, code):
    """Return (url, form_fields) for Twilio's Messages API."""
    sender = settings.TWILIO_WHATSAPP_FROM
    if not sender.startswith("whatsapp:"):
        sender = "whatsapp:" + sender
    fields = {"From": sender, "To": "whatsapp:" + phone}
    if settings.TWILIO_CONTENT_SID:
        # Approved WhatsApp template from Twilio's Content Template Builder, with {{1}} = code
        fields["ContentSid"] = settings.TWILIO_CONTENT_SID
        fields["ContentVariables"] = json.dumps({"1": code})
    else:
        # Free-form text: works in the Twilio Sandbox after the user has joined it
        fields["Body"] = otp_message_text(code)
    url = f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Messages.json"
    return url, fields


def _send_twilio(phone, code):
    _require("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_WHATSAPP_FROM")
    url, fields = build_twilio_request(phone, code)
    credentials = f"{settings.TWILIO_ACCOUNT_SID}:{settings.TWILIO_AUTH_TOKEN}".encode()
    headers = {
        "Authorization": "Basic " + base64.b64encode(credentials).decode(),
        "Content-Type": "application/x-www-form-urlencoded",
    }
    _post(url, urllib.parse.urlencode(fields).encode(), headers)


# ---------------------------------------------------------------- Meta Cloud API

def build_meta_payload(phone, code):
    """JSON body for sending an approved copy-code authentication template."""
    components = [{"type": "body", "parameters": [{"type": "text", "text": code}]}]
    if settings.META_TEMPLATE_HAS_BUTTON:
        # Authentication templates with a copy-code button need the code here too
        components.append(
            {
                "type": "button",
                "sub_type": "url",
                "index": "0",
                "parameters": [{"type": "text", "text": code}],
            }
        )
    return {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone.lstrip("+"),
        "type": "template",
        "template": {
            "name": settings.META_TEMPLATE_NAME,
            "language": {"code": settings.META_TEMPLATE_LANGUAGE},
            "components": components,
        },
    }


def _send_meta(phone, code):
    _require("META_WHATSAPP_TOKEN", "META_PHONE_NUMBER_ID", "META_TEMPLATE_NAME")
    url = (
        f"https://graph.facebook.com/{settings.META_GRAPH_VERSION}/"
        f"{settings.META_PHONE_NUMBER_ID}/messages"
    )
    headers = {
        "Authorization": f"Bearer {settings.META_WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    _post(url, json.dumps(build_meta_payload(phone, code)).encode(), headers)
