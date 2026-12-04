from django.conf import settings

from .models import Payment, TestCredits


def site_extras(request):
    """Values every template can use: test credits, and whether to show Google ads."""
    user = getattr(request, "user", None)
    signed_in = bool(user and user.is_authenticated)
    ctx = {
        "payments_enabled": settings.PAYMENTS_ENABLED,
        "credit_balance": None,
        "adsense_client": settings.ADSENSE_CLIENT,
        "adsense_slot": settings.ADSENSE_SLOT,
        "show_ads": False,
        "support_email": settings.SUPPORT_EMAIL,
        "business_name": settings.BUSINESS_NAME,
    }
    if signed_in and settings.PAYMENTS_ENABLED:
        row = TestCredits.objects.filter(user=user).values_list("balance", flat=True).first()
        ctx["credit_balance"] = settings.FREE_TESTS if row is None else row
    if settings.ADSENSE_CLIENT:
        # Anyone who has bought a pack sees no ads
        ad_free = signed_in and Payment.objects.filter(user=user, status=Payment.PAID).exists()
        ctx["show_ads"] = not ad_free
    return ctx
