"""
Work out which country a visitor is in, from the IP address of the request.

India pays in rupees (Razorpay); everywhere else pays in dollars (PayPal). The lookup uses free public
services and the answer is cached per IP address, so a visitor costs at most one lookup a day.
If the country cannot be found we treat the visitor as being in India, the main market.
"""
import ipaddress
import json
import logging
import urllib.request

from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)
LOOKUP_TIMEOUT = 1.5
CACHE_SECONDS = 24 * 60 * 60


def client_ip(request):
    """The visitor's IP. Render puts it first in X-Forwarded-For."""
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    first = forwarded.split(",")[0].strip()
    return first or request.META.get("REMOTE_ADDR", "")


def _is_public(ip):
    try:
        return ipaddress.ip_address(ip).is_global
    except ValueError:
        return False


def _fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "iq-checker/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=LOOKUP_TIMEOUT) as response:
        return response.read().decode("utf-8", errors="replace").strip()


def _lookup(ip):
    """Ask a public service for the country code of an IP. Returns e.g. 'IN', or None."""
    try:
        data = json.loads(_fetch(f"https://api.country.is/{ip}"))
        code = str(data.get("country", "")).strip().upper()
        if len(code) == 2:
            return code
    except Exception as exc:  # network error, bad JSON, rate limit...
        logger.warning("country.is lookup failed for %s: %s", ip, exc)
    try:
        code = _fetch(f"https://ipapi.co/{ip}/country/").upper()
        if len(code) == 2 and code.isalpha():
            return code
    except Exception as exc:
        logger.warning("ipapi.co lookup failed for %s: %s", ip, exc)
    return None


def country_code(request):
    """Two-letter country code of the visitor, or None when it can't be found."""
    if settings.FORCE_COUNTRY:
        return settings.FORCE_COUNTRY
    ip = client_ip(request)
    if not _is_public(ip):
        return None
    key = f"geo-country:{ip}"
    cached = cache.get(key)
    if cached is not None:
        return cached or None
    code = _lookup(ip)
    cache.set(key, code or "", CACHE_SECONDS if code else 300)  # try again soon after a failure
    return code


def region(request):
    """'IN' for visitors in India (or unknown), 'INTL' for everyone else."""
    code = country_code(request)
    return "INTL" if code and code != "IN" else "IN"
