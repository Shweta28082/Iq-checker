from datetime import date
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from iqtest.models import TestAttempt

from .models import PhoneOTP, Profile
from .phone import InvalidPhone, normalize_phone

User = get_user_model()
CODE = "123456"


class PhoneNormalizeTests(TestCase):
    def test_formats(self):
        self.assertEqual(normalize_phone("98765 43210"), "+919876543210")
        self.assertEqual(normalize_phone("098765-43210"), "+919876543210")
        self.assertEqual(normalize_phone("+91 98765 43210"), "+919876543210")
        self.assertEqual(normalize_phone("0044 7911 123456"), "+447911123456")

    def test_invalid(self):
        for bad in ["", "12345", "abc", "+0123456789"]:
            with self.assertRaises(InvalidPhone):
                normalize_phone(bad)


@override_settings(WHATSAPP_PROVIDER="console", OTP_DEMO_MODE=False)
@mock.patch("accounts.otp.generate_code", return_value=CODE)
class OTPFlowTests(TestCase):
    def make_user(self, phone="+919876543210"):
        user = User.objects.create(username=phone.lstrip("+"), first_name="Asha")
        Profile.objects.create(user=user, phone=phone, date_of_birth=date(2000, 1, 1))
        return user

    def test_signup_then_verify_creates_account(self, _):
        r = self.client.post(reverse("signup"), {
            "first_name": "Ravi", "phone": "9876543210", "date_of_birth": "2010-05-05", "email": "",
        })
        self.assertRedirects(r, reverse("verify_otp"))
        self.assertFalse(User.objects.exists())  # not created until verified

        r = self.client.post(reverse("verify_otp"), {"code": CODE})
        self.assertRedirects(r, reverse("dashboard"))
        profile = Profile.objects.get(phone="+919876543210")
        self.assertEqual(profile.user.first_name, "Ravi")
        self.assertFalse(profile.user.has_usable_password())

    def test_login_with_otp(self, _):
        self.make_user()
        r = self.client.post(reverse("login"), {"phone": "+91 98765 43210"})
        self.assertRedirects(r, reverse("verify_otp"))
        r = self.client.post(reverse("verify_otp"), {"code": CODE})
        self.assertRedirects(r, reverse("dashboard"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_unknown_number_cannot_login(self, _):
        r = self.client.post(reverse("login"), {"phone": "9999999999"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "sign up first")

    def test_wrong_code_and_lockout(self, _):
        self.make_user()
        self.client.post(reverse("login"), {"phone": "9876543210"})
        for _ in range(5):
            r = self.client.post(reverse("verify_otp"), {"code": "000000"})
        self.assertContains(r, "Too many wrong attempts")
        r = self.client.post(reverse("verify_otp"), {"code": CODE})  # correct, but locked now
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_resend_cooldown(self, _):
        self.make_user()
        self.client.post(reverse("login"), {"phone": "9876543210"})
        self.client.post(reverse("resend_otp"))
        self.assertEqual(PhoneOTP.objects.count(), 1)  # second request blocked by cooldown

    def test_cannot_see_other_users_result(self, _):
        owner = self.make_user("+919000000001")
        attempt = TestAttempt.objects.create(
            user=owner, age_at_test=25, age_group="adult", score=8, total_questions=12,
            iq_score=104, category="Average",
        )
        self.client.force_login(self.make_user("+919000000002"))
        self.assertEqual(self.client.get(reverse("result", args=[attempt.pk])).status_code, 404)

    def test_dashboard_requires_login(self, _):
        r = self.client.get(reverse("dashboard"))
        self.assertRedirects(r, reverse("login") + "?next=" + reverse("dashboard"))
