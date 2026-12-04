from django.urls import path

from . import views

urlpatterns = [
    path("pricing/", views.pricing, name="pricing"),
    path("payments/checkout/", views.checkout, name="checkout"),
    path("payments/verify/", views.verify, name="verify_payment"),
    path("payments/webhook/", views.webhook, name="razorpay_webhook"),
]
