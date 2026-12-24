"""Django settings for the IQ Checker project.

Works locally out of the box (SQLite, DEBUG on) and in production on Render
(PostgreSQL via DATABASE_URL, DEBUG off, static files served by WhiteNoise).
"""
import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

# Render sets the RENDER environment variable on every service.
ON_RENDER = "RENDER" in os.environ

# On Render, SECRET_KEY is generated automatically (see render.yaml).
SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "django-insecure-local-dev-key-only-9f8a7b6c5d4e3f2a1b0c",
)
DEBUG = os.environ.get("DEBUG", "False" if ON_RENDER else "True") == "True"

ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
CSRF_TRUSTED_ORIGINS = []
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_EXTERNAL_HOSTNAME}")

# Optional: comma-separated custom domains, e.g. "iq.example.com,www.iq.example.com"
for host in filter(None, os.environ.get("EXTRA_ALLOWED_HOSTS", "").split(",")):
    ALLOWED_HOSTS.append(host.strip())
    CSRF_TRUSTED_ORIGINS.append(f"https://{host.strip()}")

if not DEBUG:
    # Render terminates HTTPS at its proxy
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Project apps
    "accounts",
    "iqtest",
    "payments",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# The company website lives in company_site/ and is served at the site root
# (/, /style.css, /assets/..., /services/...). The IQ Checker app is under /iqcheck/.
WHITENOISE_ROOT = BASE_DIR / "company_site"
WHITENOISE_INDEX_FILE = True

ROOT_URLCONF = "iqproject.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "payments.context.site_extras",
            ],
        },
    },
]

WSGI_APPLICATION = "iqproject.wsgi.application"

# Uses DATABASE_URL (PostgreSQL); falls back to local SQLite only on your own computer.
# On Render a missing DATABASE_URL would silently use a temporary file and lose every user, so stop instead.
if ON_RENDER and not os.environ.get("DATABASE_URL"):
    raise RuntimeError("DATABASE_URL is not set. Add your PostgreSQL connection string in Render -> Environment.")
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=600,
        conn_health_checks=True,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"  # filled by `collectstatic` during the build
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# IQ test settings
IQ_TEST_TIME_LIMIT_MINUTES = 15

# ---------------------------------------------------------------- WhatsApp OTP login
# Numbers typed without a country code get this one (91 = India).
DEFAULT_COUNTRY_CODE = os.environ.get("DEFAULT_COUNTRY_CODE", "91")

# "console" (prints code in server log), "twilio" or "meta". See accounts/whatsapp.py
WHATSAPP_PROVIDER = os.environ.get("WHATSAPP_PROVIDER", "console").strip().lower()

# Twilio — https://console.twilio.com
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "")
TWILIO_WHATSAPP_FROM = os.environ.get("TWILIO_WHATSAPP_FROM", "+14155238886")  # Twilio Sandbox number
TWILIO_CONTENT_SID = os.environ.get("TWILIO_CONTENT_SID", "")  # optional approved template (HX...)

# Meta WhatsApp Cloud API — https://developers.facebook.com
META_WHATSAPP_TOKEN = os.environ.get("META_WHATSAPP_TOKEN", "")
META_PHONE_NUMBER_ID = os.environ.get("META_PHONE_NUMBER_ID", "")
META_TEMPLATE_NAME = os.environ.get("META_TEMPLATE_NAME", "")
META_TEMPLATE_LANGUAGE = os.environ.get("META_TEMPLATE_LANGUAGE", "en_US")
META_TEMPLATE_HAS_BUTTON = os.environ.get("META_TEMPLATE_HAS_BUTTON", "True") == "True"
META_GRAPH_VERSION = os.environ.get("META_GRAPH_VERSION", "v25.0")

OTP_LENGTH = 6
OTP_EXPIRY_SECONDS = 5 * 60
OTP_MAX_ATTEMPTS = 5
OTP_RESEND_COOLDOWN_SECONDS = 60
OTP_MAX_PER_HOUR = 5

# ---------------------------------------------------------------- Email OTP login
# "console" (prints code in server log), "brevo" (HTTP API, works on Render free)
# or "smtp" (blocked on Render's free plan). See accounts/emailer.py
EMAIL_PROVIDER = os.environ.get("EMAIL_PROVIDER", "console").strip().lower()
EMAIL_FROM = os.environ.get("EMAIL_FROM", "")            # must be a verified sender in Brevo
EMAIL_FROM_NAME = os.environ.get("EMAIL_FROM_NAME", "IQ Checker")
BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "")
# SMTP (only used when EMAIL_PROVIDER=smtp)
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = True
EMAIL_TIMEOUT = 10

# Shows the OTP on screen. Handy for local testing or a classroom demo,
# but anyone could log in as anyone — NEVER leave this on for real users.
OTP_DEMO_MODE = os.environ.get("OTP_DEMO_MODE", "True" if DEBUG else "False") == "True"

# Print app logs (including console-mode OTPs) to the terminal / Render Logs
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"accounts": {"handlers": ["console"], "level": "INFO"}},
}

# ---------------------------------------------------------------- Payments (Razorpay)
# Get the keys at https://dashboard.razorpay.com -> Account & Settings -> API Keys.
# Without them, visitors in India cannot pay, so nobody in India can take a test.
RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "").strip()
RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "").strip()
RAZORPAY_WEBHOOK_SECRET = os.environ.get("RAZORPAY_WEBHOOK_SECRET", "").strip()
API_CHECKOUT_ENABLED = bool(RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET)

# ---------------------------------------------------------------- Price per test
# Every test is paid, there is no free test and no pack. Visitors in India pay in rupees through
# Razorpay; everyone else pays in US dollars through PayPal. Prices live here on the server and are
# never taken from the browser.
PRICE_INR = int(os.environ.get("PRICE_INR", "99"))
PRICE_USD = os.environ.get("PRICE_USD", "2.99").strip()
# How people in India pay: "button" (the hosted Razorpay payment button; the webhook emails the test link) or
# "checkout" (our own form + Razorpay API checkout).
INDIA_PAYMENT = os.environ.get("INDIA_PAYMENT", "button").strip().lower()
# Who takes the dollar payment outside India: "razorpay" (International Payments on your Razorpay account) or "paypal".
INTERNATIONAL_PROVIDER = os.environ.get("INTERNATIONAL_PROVIDER", "razorpay").strip().lower()

# ---------------------------------------------------------------- PayPal (visitors outside India)
# Create an app at https://developer.paypal.com -> Apps & Credentials, and copy its Client ID and Secret.
# PAYPAL_MODE is "sandbox" while testing and "live" for real payments.
PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID", "").strip()
PAYPAL_CLIENT_SECRET = os.environ.get("PAYPAL_CLIENT_SECRET", "").strip()
PAYPAL_MODE = os.environ.get("PAYPAL_MODE", "live").strip().lower()
PAYPAL_ENABLED = bool(PAYPAL_CLIENT_ID and PAYPAL_CLIENT_SECRET)

# ---------------------------------------------------------------- Where is the visitor? (price by country)
# The country comes from the visitor's IP address. Set FORCE_COUNTRY (for example "IN" or "US") to test.
FORCE_COUNTRY = os.environ.get("FORCE_COUNTRY", "").strip().upper()
# The public address of the site, used for the links in emails
SITE_URL = os.environ.get("SITE_URL", "https://goodlance.solutions").strip().rstrip("/")
BUSINESS_NAME = os.environ.get("BUSINESS_NAME", "IQ Checker")
SUPPORT_EMAIL = os.environ.get("SUPPORT_EMAIL", "")

# ---------------------------------------------------------------- Google AdSense
# ADSENSE_CLIENT looks like ca-pub-1234567890123456. Leave empty to show no ads.
ADSENSE_CLIENT = os.environ.get("ADSENSE_CLIENT", "").strip()
# Optional: the ad unit id (data-ad-slot) for the fixed banner boxes. Without it, only Auto ads run.
ADSENSE_SLOT = os.environ.get("ADSENSE_SLOT", "").strip()
