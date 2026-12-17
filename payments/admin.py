from django.contrib import admin

from . import orders
from .models import Payment, TestCredits, TestOrder


@admin.register(TestOrder)
class TestOrderAdmin(admin.ModelAdmin):
    list_display = ("email", "phone", "provider", "amount_display", "status", "iq_score", "created_at", "submitted_at")
    list_filter = ("status", "provider", "currency")
    search_fields = ("email", "phone", "provider_order_id", "provider_payment_id")
    readonly_fields = ("token", "created_at", "paid_at", "submitted_at", "review", "question_ids", "saved_answers")
    actions = ["mark_paid_and_email"]

    @admin.action(description="Mark as paid and email the test link (use only after checking the payment)")
    def mark_paid_and_email(self, request, queryset):
        done = sum(1 for order in queryset if orders.mark_paid(order.pk, order.provider_payment_id or "manual"))
        self.message_user(request, f"{done} order(s) marked as paid and emailed.")


# Older models from the pack-and-login version, kept so the earlier records stay visible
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
