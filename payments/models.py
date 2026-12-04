from django.conf import settings
from django.db import models


class TestCredits(models.Model):
    """How many tests a user can still take. New users start with settings.FREE_TESTS."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="credits")
    balance = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.user} — {self.balance} test(s)"


class Payment(models.Model):
    """One Razorpay order. Credits are added exactly once, when it first becomes 'paid'."""

    CREATED, PAID = "created", "paid"
    STATUS_CHOICES = [(CREATED, "Created"), (PAID, "Paid")]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payments")
    pack_key = models.CharField(max_length=30)
    tests = models.PositiveIntegerField()
    amount_paise = models.PositiveIntegerField()
    razorpay_order_id = models.CharField(max_length=64, unique=True)
    razorpay_payment_id = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=CREATED)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.razorpay_order_id} ({self.status}, ₹{self.amount_paise / 100:.0f})"
