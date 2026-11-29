"""
OTP logic: create, send and verify one-time codes.

Security measures:
- Codes are random (secrets module), 6 digits, and only an HMAC hash is stored.
- Codes expire (OTP_EXPIRY_SECONDS) and allow OTP_MAX_ATTEMPTS wrong guesses.
- Resend cooldown (OTP_RESEND_COOLDOWN_SECONDS) and an hourly cap per number
  (OTP_MAX_PER_HOUR) stop spamming someone's WhatsApp.
"""
import hashlib
import hmac
import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import PhoneOTP
from .phone import mask_phone
from .whatsapp import WhatsAppError, send_otp

logger = logging.getLogger(__name__)


class OTPError(Exception):
    """A user-facing problem (message is safe to show on the page)."""


def generate_code():
    return f"{secrets.randbelow(10 ** settings.OTP_LENGTH):0{settings.OTP_LENGTH}d}"


def _hash(phone, code):
    message = f"{phone}:{code}".encode()
    return hmac.new(settings.SECRET_KEY.encode(), message, hashlib.sha256).hexdigest()


def seconds_until_resend(phone):
    last = PhoneOTP.objects.filter(phone=phone).order_by("-created_at").first()
    if not last:
        return 0
    elapsed = (timezone.now() - last.created_at).total_seconds()
    return max(0, int(settings.OTP_RESEND_COOLDOWN_SECONDS - elapsed))


def request_otp(phone, purpose):
    """Create a new code and send it on WhatsApp. Returns the code (used only for demo mode)."""
    now = timezone.now()

    # House-keeping: drop codes older than a day
    PhoneOTP.objects.filter(created_at__lt=now - timedelta(days=1)).delete()

    if PhoneOTP.objects.filter(phone=phone, created_at__gte=now - timedelta(hours=1)).count() >= settings.OTP_MAX_PER_HOUR:
        raise OTPError("Too many codes requested for this number. Please try again in an hour.")

    wait = seconds_until_resend(phone)
    if wait:
        raise OTPError(f"Please wait {wait} seconds before requesting a new code.")

    # Only the newest code is valid
    PhoneOTP.objects.filter(phone=phone, is_used=False).update(is_used=True)

    code = generate_code()
    otp = PhoneOTP.objects.create(
        phone=phone,
        purpose=purpose,
        code_hash=_hash(phone, code),
        expires_at=now + timedelta(seconds=settings.OTP_EXPIRY_SECONDS),
    )
    try:
        send_otp(phone, code)
    except WhatsAppError as exc:
        otp.delete()
        logger.error("WhatsApp OTP could not be sent to %s: %s", mask_phone(phone), exc)
        raise OTPError(
            "We couldn't send the WhatsApp message right now. "
            "Check the number and try again in a minute."
        )
    return code


def verify_otp(phone, purpose, code):
    """Raise OTPError if the code is wrong/expired; mark it used if correct."""
    otp = (
        PhoneOTP.objects.filter(phone=phone, purpose=purpose, is_used=False)
        .order_by("-created_at")
        .first()
    )
    if otp is None:
        raise OTPError("This code is no longer valid. Please request a new one.")

    if timezone.now() > otp.expires_at:
        otp.is_used = True
        otp.save(update_fields=["is_used"])
        raise OTPError("This code has expired. Please request a new one.")

    if not hmac.compare_digest(otp.code_hash, _hash(phone, code.strip())):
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
