import uuid

from django.conf import settings
from django.db import models

from iqtest.scoring import iq_category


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


class TestOrder(models.Model):
    """
    One paid test. A visitor enters an email and phone number, pays, and gets a private link to take
    the test; the result is saved here and emailed. No account or login is needed.
    (The older Payment and TestCredits models above belong to the earlier pack-and-login version.)
    """

    CREATED, PAID = "created", "paid"
    STATUS_CHOICES = [(CREATED, "Created"), (PAID, "Paid")]
    RAZORPAY, PAYPAL = "razorpay", "paypal"
    PROVIDER_CHOICES = [(RAZORPAY, "Razorpay"), (PAYPAL, "PayPal")]

    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    email = models.EmailField()
    phone = models.CharField(max_length=20)

    # Payment
    provider = models.CharField(max_length=10, choices=PROVIDER_CHOICES)
    currency = models.CharField(max_length=3)
    amount_minor = models.PositiveIntegerField(help_text="Paise for INR, cents for USD")
    provider_order_id = models.CharField(max_length=64, unique=True, null=True, blank=True)
    provider_payment_id = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=CREATED)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    # The test in progress
    question_ids = models.JSONField(default=list, blank=True)
    saved_answers = models.JSONField(default=dict, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)

    # The result
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Number of correct answers")
    total_questions = models.PositiveSmallIntegerField(null=True, blank=True)
    iq_score = models.PositiveSmallIntegerField(null=True, blank=True)
    category = models.CharField(max_length=40, blank=True)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    review = models.JSONField(default=list, blank=True, help_text="Per-question review snapshot")
    result_emailed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.email} ({self.status}, {self.amount_display})"

    @property
    def amount_display(self):
        if self.currency == "INR":
            return f"\u20b9{self.amount_minor // 100}"
        return f"${self.amount_minor / 100:.2f}"

    @property
    def percentage(self):
        return round(100 * self.score / self.total_questions) if self.total_questions else 0

    @property
    def category_description(self):
        return iq_category(self.iq_score)[1] if self.iq_score is not None else ""

    @property
    def time_taken_display(self):
        minutes, seconds = divmod(self.time_taken_seconds, 60)
        return f"{minutes}m {seconds:02d}s"
