from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from iqtest.models import TestAttempt

from .models import PhoneOTP, Profile
from .phone import InvalidPhone, mask_email, normalize_phone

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

    def test_mask_email(self):
        self.assertEqual(mask_email("shweta@gmail.com"), "sh••••@gmail.com")


@override_settings(WHATSAPP_PROVIDER="console", EMAIL_PROVIDER="console", OTP_DEMO_MODE=False)
@mock.patch("accounts.otp.generate_code", return_value=CODE)
class OTPFlowTests(TestCase):
    def make_user(self, phone="+919876543210", email="", email_verified=False):
        user = User.objects.create(username=phone.lstrip("+") if phone else "u_" + email, first_name="Asha", email=email)
        Profile.objects.create(user=user, phone=phone or None, email_verified=email_verified)
        return user

    def logged_in(self):
        return "_auth_user_id" in self.client.session

    # ---- WhatsApp
    def test_signup_with_whatsapp(self, _):
        r = self.client.post(reverse("signup"), {
            "first_name": "Ravi", "method": "whatsapp", "phone": "9876543210",
            "email": "",
        })
        self.assertRedirects(r, reverse("verify_otp"))
        self.assertFalse(User.objects.exists())  # not created until verified
        r = self.client.post(reverse("verify_otp"), {"code": CODE})
        self.assertRedirects(r, reverse("dashboard"))
        profile = Profile.objects.get(phone="+919876543210")
        self.assertFalse(profile.user.has_usable_password())

    def test_login_with_whatsapp(self, _):
        self.make_user()
        r = self.client.post(reverse("login"), {"method": "whatsapp", "phone": "+91 98765 43210"})
        self.assertRedirects(r, reverse("verify_otp"))
        self.client.post(reverse("verify_otp"), {"code": CODE})
        self.assertTrue(self.logged_in())

    def test_unknown_number_cannot_login(self, _):
        r = self.client.post(reverse("login"), {"method": "whatsapp", "phone": "9999999999"})
        self.assertContains(r, "sign up first")

    # ---- Email
    def test_signup_with_email(self, _):
        r = self.client.post(reverse("signup"), {
            "first_name": "Meera", "method": "email", "phone": "", "email": "Meera@Example.com",
        })
        self.assertRedirects(r, reverse("verify_otp"))
        self.client.post(reverse("verify_otp"), {"code": CODE})
        user = User.objects.get(email="meera@example.com")
        self.assertTrue(user.profile.email_verified)
        self.assertIsNone(user.profile.phone)
        self.assertTrue(self.logged_in())

    def test_login_with_verified_email(self, _):
        self.make_user(phone=None, email="asha@example.com", email_verified=True)
        r = self.client.post(reverse("login"), {"method": "email", "email": "ASHA@example.com"})
        self.assertRedirects(r, reverse("verify_otp"))
        self.client.post(reverse("verify_otp"), {"code": CODE})
        self.assertTrue(self.logged_in())

    def test_unverified_email_cannot_login(self, _):
        self.make_user(email="asha@example.com", email_verified=False)
        r = self.client.post(reverse("login"), {"method": "email", "email": "asha@example.com"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(PhoneOTP.objects.exists())

    def test_hidden_field_is_ignored(self, _):
        """Junk in the phone box shouldn't block an email login."""
        self.make_user(phone=None, email="asha@example.com", email_verified=True)
        r = self.client.post(reverse("login"), {"method": "email", "email": "asha@example.com", "phone": "abc"})
        self.assertRedirects(r, reverse("verify_otp"))

    def test_add_email_from_profile(self, _):
        user = self.make_user()
        self.client.force_login(user)
        r = self.client.post(reverse("add_contact", args=["email"]), {"email": "asha@example.com"})
        self.assertRedirects(r, reverse("verify_otp"))
        r = self.client.post(reverse("verify_otp"), {"code": CODE})
        self.assertRedirects(r, reverse("profile"))
        user.refresh_from_db()
        self.assertEqual(user.email, "asha@example.com")
        self.assertTrue(user.profile.email_verified)

    # ---- Security
    def test_wrong_code_and_lockout(self, _):
        self.make_user()
        self.client.post(reverse("login"), {"method": "whatsapp", "phone": "9876543210"})
        for _i in range(5):
            r = self.client.post(reverse("verify_otp"), {"code": "000000"})
        self.assertContains(r, "Too many wrong attempts")
        self.client.post(reverse("verify_otp"), {"code": CODE})  # correct, but locked now
        self.assertFalse(self.logged_in())

    def test_resend_cooldown(self, _):
        self.make_user()
        self.client.post(reverse("login"), {"method": "whatsapp", "phone": "9876543210"})
        self.client.post(reverse("resend_otp"))
        self.assertEqual(PhoneOTP.objects.count(), 1)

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


@override_settings(WHATSAPP_PROVIDER="console", EMAIL_PROVIDER="console")
class AgeTestFlow(TestCase):
    def setUp(self):
        self.user = User.objects.create(username="u1", first_name="A")
        Profile.objects.create(user=self.user, phone="+919000000009")
        self.client.force_login(self.user)

    def test_test_requires_age_first(self):
        r = self.client.get(reverse("take_test"))
        self.assertRedirects(r, reverse("test_intro"))

    def test_invalid_age_rejected(self):
        r = self.client.post(reverse("test_intro"), {"age": 3})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "ages 6 and up")

    def test_difficulty_depends_on_age(self):
        from iqtest.questions import QUESTIONS_BY_ID
        def avg(age):
            self.client.post(reverse("test_intro"), {"age": age})
            ids = self.client.session["iq_test"]["question_ids"]
            return sum(QUESTIONS_BY_ID[i]["level"] for i in ids) / len(ids)
        self.assertLess(avg(7), avg(14))
        self.assertLess(avg(14), avg(30))

    def test_full_test_saves_result(self):
        from iqtest.models import TestAttempt
        self.client.post(reverse("test_intro"), {"age": 30})
        r = self.client.get(reverse("take_test"))
        self.assertEqual(r.status_code, 200)
        r = self.client.post(reverse("take_test"), {})
        attempt = TestAttempt.objects.get(user=self.user)
        self.assertEqual(attempt.age_at_test, 30)
        self.assertRedirects(r, reverse("result", args=[attempt.pk]))
