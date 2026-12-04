"""Test credits: every test costs one credit. Safe against double-spending and double-crediting."""
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import Payment, TestCredits


def get_account(user):
    account, _ = TestCredits.objects.get_or_create(user=user, defaults={"balance": settings.FREE_TESTS})
    return account


def balance(user):
    return get_account(user).balance


def spend_credit(user):
    """Take one credit. Returns False (and changes nothing) when the user has none."""
    if not settings.PAYMENTS_ENABLED or user.is_staff:
        return True  # payments off, or an admin: tests are free
    account = get_account(user)
    # One atomic UPDATE: two tabs clicking at once can never spend the same credit twice
    return TestCredits.objects.filter(pk=account.pk, balance__gt=0).update(balance=F("balance") - 1) == 1


def mark_paid(payment_id_in_db, razorpay_payment_id):
    """Add the credits for a payment exactly once. Returns True only the first time."""
    with transaction.atomic():
        payment = Payment.objects.select_for_update().get(pk=payment_id_in_db)
        if payment.status == Payment.PAID:
            return False
        payment.status = Payment.PAID
        payment.razorpay_payment_id = razorpay_payment_id
        payment.paid_at = timezone.now()
        payment.save(update_fields=["status", "razorpay_payment_id", "paid_at"])
        account = get_account(payment.user)
        TestCredits.objects.filter(pk=account.pk).update(balance=F("balance") + payment.tests)
        return True
