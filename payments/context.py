from django.conf import settings


def site_extras(request):
    """Values every template can use."""
    return {
        "adsense_client": settings.ADSENSE_CLIENT,
        "adsense_slot": settings.ADSENSE_SLOT,
        "show_ads": bool(settings.ADSENSE_CLIENT),
        "support_email": settings.SUPPORT_EMAIL,
        "business_name": settings.BUSINESS_NAME,
        "price_inr": settings.PRICE_INR,
        "price_usd": settings.PRICE_USD,
    }
