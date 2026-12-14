import hashlib
import hmac
import json
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .credits import balance, mark_paid, spend_credit
from .models import Payment

User = get_user_model()
SECRET = "test_secret"
WEBHOOK = "hook_secret"
ON = dict(
    PAYMENTS_ENABLED=True,
    API_CHECKOUT_ENABLED=True,
    RAZORPAY_KEY_ID="rzp_test_x",
    RAZORPAY_KEY_SECRET=SECRET,
    RAZORPAY_WEBHOOK_SECRET=WEBHOOK,
    FREE_TESTS=1,
)


def sign(order_id, payment_id):
    return hmac.new(SECRET.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()


@override_settings(**ON)
class CreditTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("amy", password="x")

    def test_new_user_gets_free_test_then_runs_out(self):
        self.assertTrue(spend_credit(self.user))
        self.assertEqual(balance(self.user), 0)
        self.assertFalse(spend_credit(self.user))
        self.assertEqual(balance(self.user), 0)

    def test_payments_off_means_unlimited(self):
        with override_settings(PAYMENTS_ENABLED=False):
            for _ in range(5):
                self.assertTrue(spend_credit(self.user))

    def test_mark_paid_adds_credits_only_once(self):
        p = Payment.objects.create(user=self.user, pack_key="pack5", tests=5, amount_paise=9900, razorpay_order_id="order_1")
        self.assertTrue(mark_paid(p.pk, "pay_1"))
        self.assertFalse(mark_paid(p.pk, "pay_1"))
        self.assertEqual(balance(self.user), 1 + 5)


@override_settings(**ON)
class FlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("bob", password="x", first_name="Bob")
        self.client.force_login(self.user)

    def test_second_test_needs_credit(self):
        data = {"group": "20+"}
        r1 = self.client.post(reverse("test_intro"), data)
        self.assertRedirects(r1, reverse("take_test"), fetch_redirect_response=False)
        r2 = self.client.post(reverse("test_intro"), data)
        self.assertRedirects(r2, reverse("pricing"), fetch_redirect_response=False)

    def test_pricing_page_shows_razorpay_buttons_for_packs_with_a_button_id(self):
        packs = [
            {"key": "pack5", "tests": 5, "price": 99, "button_id": "pl_TEST99"},
            {"key": "pack10", "tests": 10, "price": 179, "button_id": "pl_TEST179"},
        ]
        with override_settings(TEST_PACKS=packs):
            r = self.client.get(reverse("pricing"))
        self.assertContains(r, 'data-payment_button_id="pl_TEST99"')
        self.assertContains(r, 'data-payment_button_id="pl_TEST179"')
        self.assertContains(r, "After you pay")
        self.assertNotContains(r, "Pay with Razorpay")

    def test_pack_without_button_id_uses_the_automatic_checkout(self):
        packs = [{"key": "pack5", "tests": 5, "price": 99, "button_id": ""}]
        with override_settings(TEST_PACKS=packs):
            r = self.client.get(reverse("pricing"))
        self.assertContains(r, "Pay with Razorpay")
        self.assertNotContains(r, "payment-button.js")

    def test_pricing_page_lists_packs(self):
        r = self.client.get(reverse("pricing"))
        self.assertContains(r, "5 tests")
        self.assertContains(r, "10 tests")

    def test_checkout_uses_server_price_and_saves_order(self):
        with mock.patch("payments.views.razorpay.create_order", return_value={"id": "order_abc"}) as co:
            r = self.client.post(reverse("checkout"), {"pack": "pack5", "amount": "1"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(co.call_args.args[0], 9900)  # ₹99 from settings, not from the browser
        p = Payment.objects.get(razorpay_order_id="order_abc")
        self.assertEqual((p.tests, p.amount_paise, p.status), (5, 9900, "created"))

    def test_checkout_sends_no_phone_unless_profile_has_one(self):
        with mock.patch("payments.views.razorpay.create_order", return_value={"id": "order_p"}):
            r = self.client.post(reverse("checkout"), {"pack": "pack5"})
        options = r.context["options"]
        self.assertEqual(options["prefill"]["contact"], "")
        self.assertIs(options["remember_customer"], False)

    def test_unknown_pack_rejected(self):
        r = self.client.post(reverse("checkout"), {"pack": "free_forever"})
        self.assertEqual(r.status_code, 400)

    def _order(self):
        return Payment.objects.create(user=self.user, pack_key="pack5", tests=5, amount_paise=9900, razorpay_order_id="order_9")

    def test_verify_good_signature_adds_credits(self):
        self._order()
        r = self.client.post(reverse("verify_payment"), {
            "razorpay_order_id": "order_9", "razorpay_payment_id": "pay_9", "razorpay_signature": sign("order_9", "pay_9")})
        self.assertRedirects(r, reverse("test_intro"), fetch_redirect_response=False)
        self.assertEqual(balance(self.user), 6)
        # Submitting the same confirmation again changes nothing
        self.client.post(reverse("verify_payment"), {
            "razorpay_order_id": "order_9", "razorpay_payment_id": "pay_9", "razorpay_signature": sign("order_9", "pay_9")})
        self.assertEqual(balance(self.user), 6)

    def test_verify_bad_signature_adds_nothing(self):
        self._order()
        r = self.client.post(reverse("verify_payment"), {
            "razorpay_order_id": "order_9", "razorpay_payment_id": "pay_9", "razorpay_signature": "forged"})
        self.assertRedirects(r, reverse("pricing"), fetch_redirect_response=False)
        self.assertEqual(balance(self.user), 1)
        self.assertEqual(Payment.objects.get().status, "created")

    def test_cannot_claim_someone_elses_order(self):
        other = User.objects.create_user("eve", password="x")
        Payment.objects.create(user=other, pack_key="pack5", tests=5, amount_paise=9900, razorpay_order_id="order_x")
        self.client.post(reverse("verify_payment"), {
            "razorpay_order_id": "order_x", "razorpay_payment_id": "pay_x", "razorpay_signature": sign("order_x", "pay_x")})
        self.assertEqual(balance(self.user), 1)
        self.assertEqual(balance(other), 1)

    def _hook(self, order_id, amount, event="payment.captured", secret=WEBHOOK):
        body = json.dumps({"event": event, "payload": {"payment": {"entity": {"id": "pay_w", "order_id": order_id, "amount": amount}}}}).encode()
        sig = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
        return self.client.post(reverse("razorpay_webhook"), data=body, content_type="application/json", HTTP_X_RAZORPAY_SIGNATURE=sig)

    def test_webhook_adds_credits_once(self):
        self._order()
        self.assertEqual(self._hook("order_9", 9900).status_code, 200)
        self._hook("order_9", 9900)
        self.assertEqual(balance(self.user), 6)

    def test_webhook_bad_signature_or_amount_ignored(self):
        self._order()
        self.assertEqual(self._hook("order_9", 9900, secret="wrong").status_code, 400)
        self._hook("order_9", 100)  # wrong amount
        self.assertEqual(balance(self.user), 1)

    def test_lost_confirmation_is_recovered_from_razorpay(self):
        self._order()
        paid = {"id": "pay_r", "amount": 9900, "status": "captured"}
        with mock.patch("payments.views.razorpay.captured_payment_for_order", return_value=paid):
            self.client.get(reverse("pricing"))
            self.client.get(reverse("pricing"))  # a second visit must not add again
        self.assertEqual(balance(self.user), 6)

    def test_unpaid_order_is_not_credited_by_reconcile(self):
        self._order()
        with mock.patch("payments.views.razorpay.captured_payment_for_order", return_value=None):
            self.client.get(reverse("pricing"))
        self.assertEqual(balance(self.user), 1)

    def test_visiting_verify_page_directly_redirects(self):
        with mock.patch("payments.views.razorpay.captured_payment_for_order", return_value=None):
            r = self.client.get(reverse("verify_payment"))
        self.assertRedirects(r, reverse("test_intro"), fetch_redirect_response=False)

    def test_pages_need_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("pricing")).status_code, 302)


class AdTests(TestCase):
    @override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456", ADSENSE_SLOT="999")
    def test_ads_on_home_not_on_test_page_not_for_buyers(self):
        self.assertContains(self.client.get(reverse("home")), "adsbygoogle.js?client=ca-pub-1234567890123456")
        user = User.objects.create_user("cat", password="x")
        self.client.force_login(user)
        self.client.post(reverse("test_intro"), {"group": "20+"})
        self.assertNotContains(self.client.get(reverse("take_test")), "adsbygoogle")
        Payment.objects.create(user=user, pack_key="pack5", tests=5, amount_paise=9900, razorpay_order_id="o", status="paid")
        self.assertNotContains(self.client.get(reverse("home")), "adsbygoogle")

    @override_settings(ADSENSE_CLIENT="")
    def test_no_ads_without_client_id(self):
        self.assertNotContains(self.client.get(reverse("home")), "adsbygoogle")

    @override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456")
    def test_ads_txt(self):
        r = self.client.get("/ads.txt")
        self.assertEqual(r.content.decode(), "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0\n")

    def test_policy_pages_open(self):
        for name in ("privacy", "terms", "refunds", "contact"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
