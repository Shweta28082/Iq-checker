"""
OTP logic: create, send and verify one-time codes, by WhatsApp or email.

Security measures:
- Codes are random (secrets module), 6 digits, and only an HMAC hash is stored.
- Codes expire (OTP_EXPIRY_SECONDS) and allow OTP_MAX_ATTEMPTS wrong guesses.
- Resend cooldown (OTP_RESEND_COOLDOWN_SECONDS) and an hourly cap per phone/email
  (OTP_MAX_PER_HOUR) stop spamming someone's inbox.
"""
import hashlib
import hmac
import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .emailer import EmailSendError, send_otp_email
from .models import PhoneOTP
from .phone import mask_target
from .whatsapp import WhatsAppError, send_otp as send_whatsapp_otp

logger = logging.getLogger(__name__)

CHANNELS = ("whatsapp", "email")


class OTPError(Exception):
    """A user-facing problem (message is safe to show on the page)."""


def generate_code():
    return f"{secrets.randbelow(10 ** settings.OTP_LENGTH):0{settings.OTP_LENGTH}d}"


def _hash(target, code):
    message = f"{target}:{code}".encode()
    return hmac.new(settings.SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()


def seconds_until_resend(target):
    last = PhoneOTP.objects.filter(target=target).order_by("-created_at").first()
    if not last:
        return 0
    elapsed = (timezone.now() - last.created_at).total_seconds()
    return max(0, int(settings.OTP_RESEND_COOLDOWN_SECONDS - elapsed))


def _deliver(target, channel, code):
    if channel == "email":
        send_otp_email(target, code)
    else:
        send_whatsapp_otp(target, code)


def request_otp(target, channel, purpose):
    """Create a new code and send it. Returns the code (used only for demo mode)."""
    if channel not in CHANNELS:
        raise ValueError(f"Unknown channel {channel!r}")
    now = timezone.now()

    # House-keeping: drop codes older than a day
    PhoneOTP.objects.filter(created_at__lt=now - timedelta(days=1)).delete()

    if PhoneOTP.objects.filter(target=target, created_at__gte=now - timedelta(hours=1)).count() >= settings.OTP_MAX_PER_HOUR:
        raise OTPError("Too many codes requested. Please try again in an hour.")

    wait = seconds_until_resend(target)
    if wait:
        raise OTPError(f"Please wait {wait} seconds before requesting a new code.")

    # Only the newest code is valid
    PhoneOTP.objects.filter(target=target, is_used=False).update(is_used=True)

    code = generate_code()
    otp = PhoneOTP.objects.create(
        target=target,
        channel=channel,
        purpose=purpose,
        code_hash=_hash(target, code),
        expires_at=now + timedelta(seconds=settings.OTP_EXPIRY_SECONDS),
    )
    try:
        _deliver(target, channel, code)
    except (WhatsAppError, EmailSendError) as exc:
        otp.delete()
        logger.error("%s OTP could not be sent to %s: %s", channel, mask_target(target), exc)
        where = "email" if channel == "email" else "WhatsApp message"
        raise OTPError(f"We couldn't send the {where} right now. Please try again in a minute.")
    return code


def verify_otp(target, purpose, code):
    """Raise OTPError if the code is wrong/expired; mark it used if correct."""
    otp = (
        PhoneOTP.objects.filter(target=target, purpose=purpose, is_used=False)
        .order_by("-created_at")
        .first()
    )
    if otp is None:
        raise OTPError("This code is no longer valid. Please request a new one.")

    if timezone.now() > otp.expires_at:
        otp.is_used = True
        otp.save(update_fields=["is_used"])
        raise OTPError("This code has expired. Please request a new one.")

    if not hmac.compare_digest(otp.code_hash, _hash(target, code.strip())):
        otp.attempts += 1
        if otp.attempts >= settings.OTP_MAX_ATTEMPTS:
            otp.is_used = True
            otp.save(update_fields=["attempts", "is_used"])
            raise OTPError("Too many wrong attempts. Please request a new code.")
        otp.save(update_fields=["attempts"])
        left = settings.OTP_MAX_ATTEMPTS - otp.attempts
        raise OTPError(f"Incorrect code. {left} attempt{'s' if left != 1 else ''} left.")

    otp.is_used = True
    otp.save(update_fields=["is_used"])
