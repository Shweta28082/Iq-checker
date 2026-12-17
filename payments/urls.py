from django.urls import path

from . import views

urlpatterns = [
    path("pay/", views.pay, name="pay"),
    path("pay/razorpay/confirm/", views.razorpay_confirm, name="razorpay_confirm"),
    path("pay/paypal/<uuid:token>/create/", views.paypal_create, name="paypal_create"),
    path("pay/paypal/<uuid:token>/capture/", views.paypal_capture, name="paypal_capture"),
    path("pay/status/<uuid:token>/", views.order_status, name="order_status"),
    path("payments/webhook/", views.webhook, name="razorpay_webhook"),
]
