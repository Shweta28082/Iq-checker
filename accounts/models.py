from datetime import date

from django.conf import settings
from django.db import models


def calculate_age(dob, today=None):
    """Return age in full years for a given date of birth."""
    today = today or date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


class Profile(models.Model):
    """Extra information for each user. Date of birth is used to age-adjust IQ."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile"
    )
    # WhatsApp number in E.164 format, e.g. +919876543210. Used to log in with OTP.
    # Nullable only so admin accounts created with `createsuperuser` can exist without one.
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    date_of_birth = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.first_name or self.user.username} ({self.phone or 'no phone'})"

    @property
    def age(self):
        return calculate_age(self.date_of_birth)


class PhoneOTP(models.Model):
    """A one-time code sent over WhatsApp. Only a hash of the code is stored."""

    PURPOSE_CHOICES = [("signup", "Sign up"), ("login", "Log in")]

    phone = models.CharField(max_length=20, db_index=True)
    purpose = models.CharField(max_length=10, choices=PURPOSE_CHOICES)
    code_hash = models.CharField(max_length=64)
    attempts = models.PositiveSmallIntegerField(default=0)
    is_used = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "phone OTP"

    def __str__(self):
        return f"{self.phone} · {self.purpose} · {self.created_at:%d %b %H:%M}"


def get_profile(user):
    """Return the user's Profile, or None if it doesn't exist yet (e.g. superusers)."""
    try:
        return user.profile
    except Profile.DoesNotExist:
        return None
