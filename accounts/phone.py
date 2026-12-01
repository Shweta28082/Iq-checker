"""Phone number helpers (no external libraries needed)."""
import re


class InvalidPhone(ValueError):
    pass


def normalize_phone(raw, default_country_code="91"):
    """
    Turn user input into E.164 format: '+<country code><number>'.

    '98765 43210'      -> '+919876543210'   (10 digits: default country code added)
    '098765 43210'     -> '+919876543210'   (leading trunk 0 removed)
    '+91-98765-43210'  -> '+919876543210'
    '0044 7911 123456' -> '+447911123456'   (00 international prefix)
    """
    if not raw or not raw.strip():
        raise InvalidPhone("Enter your WhatsApp number.")
    raw = raw.strip()
    has_plus = raw.startswith("+")
    digits = re.sub(r"\D", "", raw)

    if not has_plus:
        if digits.startswith("00"):
            digits = digits[2:]
        elif len(digits) == 11 and digits.startswith("0"):
            digits = default_country_code + digits[1:]
        elif len(digits) == 10:
            digits = default_country_code + digits

    if not 10 <= len(digits) <= 15 or digits.startswith("0"):
        raise InvalidPhone(
            "Enter a valid WhatsApp number with country code, e.g. +91 98765 43210."
        )
    return "+" + digits


def mask_phone(phone):
    """'+919876543210' -> '+91••••••3210'"""
    if not phone or len(phone) < 8:
        return phone or ""
    return phone[:3] + "•" * (len(phone) - 7) + phone[-4:]


def mask_email(email):
    """'shweta.y@gmail.com' -> 'sh••••••@gmail.com'"""
    if not email or "@" not in email:
        return email or ""
    local, domain = email.split("@", 1)
    visible = local[:2] if len(local) > 2 else local[:1]
    return visible + "•" * max(1, len(local) - len(visible)) + "@" + domain


def mask_target(target):
    return mask_email(target) if "@" in (target or "") else mask_phone(target)
