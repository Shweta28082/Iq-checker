from django.contrib import admin

from .models import Payment, TestCredits


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("razorpay_order_id", "user", "pack_key", "tests", "amount_paise", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("razorpay_order_id", "razorpay_payment_id", "user__username", "user__email")
    readonly_fields = ("created_at", "paid_at")


@admin.register(TestCredits)
class TestCreditsAdmin(admin.ModelAdmin):
    list_display = ("user", "balance")
    search_fields = ("user__username", "user__email")
