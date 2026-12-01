"""
Send OTP codes by email.

Pick a provider with the EMAIL_PROVIDER environment variable:

  console – (default) doesn't send anything; prints the code in the server log.
  brevo   – Brevo HTTP API (free: 300 emails/day). Works on Render's free plan.
  smtp    – Normal SMTP (e.g. Gmail + App Password). NOTE: Render's FREE plan
            blocks SMTP ports, so use this only locally or on a paid instance.
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils.html import escape

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 10


class EmailSendError(Exception):
    pass


def build_otp_email(code):
    """Return (subject, text_body, html_body)."""
    minutes = settings.OTP_EXPIRY_SECONDS // 60
    subject = f"{code} is your IQ Checker code"
    text = (
        f"Your IQ Checker verification code is {code}.\n\n"
        f"It expires in {minutes} minutes. If you didn't request it, you can ignore this email."
    )
    safe_code = escape(code)
    html = f"""<!doctype html>
<html><body style="margin:0;background:#f6f7fb;font-family:Arial,Helvetica,sans-serif;color:#1c1f2e">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="padding:32px 16px">
    <tr><td align="center">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
             style="max-width:440px;background:#ffffff;border:1px solid #e4e6ef;border-radius:14px;padding:28px">
        <tr><td style="font-size:18px;font-weight:bold;padding-bottom:12px">IQ Checker</td></tr>
        <tr><td style="font-size:15px;color:#6b7084;padding-bottom:18px">Your verification code is:</td></tr>
        <tr><td style="font-size:34px;font-weight:bold;letter-spacing:8px;color:#4f46e5;padding-bottom:18px">{safe_code}</td></tr>
        <tr><td style="font-size:13px;color:#6b7084">
          It expires in {minutes} minutes. If you didn't request it, you can ignore this email.
        </td></tr>
      </table>
    </td></tr>
  </table>
</body></html>"""
    return subject, text, html


def send_otp_email(email, code):
    provider = settings.EMAIL_PROVIDER
    if provider == "brevo":
        _send_brevo(email, code)
    elif provider == "smtp":
        _send_smtp(email, code)
    elif provider == "console":
        logger.warning("[Email OTP – console mode] code for %s is %s", email, code)
    else:
        raise EmailSendError(f"Unknown EMAIL_PROVIDER '{provider}'. Use console, brevo or smtp.")


# ---------------------------------------------------------------- Brevo

def build_brevo_payload(email, code):
    subject, _text, html = build_otp_email(code)
    return {
        "sender": {"name": settings.EMAIL_FROM_NAME, "email": settings.EMAIL_FROM},
        "to": [{"email": email}],
        "subject": subject,
        "htmlContent": html,
    }


def _send_brevo(email, code):
    missing = [n for n in ("BREVO_API_KEY", "EMAIL_FROM") if not getattr(settings, n, "")]
    if missing:
        raise EmailSendError("Missing settings: " + ", ".join(missing))
    request = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(build_brevo_payload(email, code)).encode(),
        headers={
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json",
            "accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS):
            pass
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        logger.error("Brevo API error %s: %s", exc.code, detail)
        raise EmailSendError(f"Brevo API returned HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        logger.error("Brevo API unreachable: %s", exc)
        raise EmailSendError("Couldn't reach the Brevo API") from exc


# ---------------------------------------------------------------- SMTP

def _send_smtp(email, code):
    subject, text, html = build_otp_email(code)
    sender = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>" if settings.EMAIL_FROM else None
    message = EmailMultiAlternatives(subject, text, sender, [email])
    message.attach_alternative(html, "text/html")
    try:
        message.send(fail_silently=False)
    except Exception as exc:  # smtplib / socket errors
        logger.error("SMTP send failed: %s", exc)
        raise EmailSendError(str(exc)) from exc
