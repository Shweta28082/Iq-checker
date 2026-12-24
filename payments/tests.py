import hashlib
import hmac
import json
from unittest import mock

from django.core.cache import cache
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from . import geo, orders, paypal, razorpay
from .models import TestOrder

SECRET, WEBHOOK = "test_secret", "hook_secret"
ON = dict(
    RAZORPAY_KEY_ID="rzp_test_x",
    RAZORPAY_KEY_SECRET=SECRET,
    RAZORPAY_WEBHOOK_SECRET=WEBHOOK,
    API_CHECKOUT_ENABLED=True,
    FORCE_COUNTRY="IN",
    INDIA_PAYMENT="checkout",
    SITE_URL="https://example.test",
)
PAYPAL_ON = dict(PAYPAL_CLIENT_ID="pp_client", PAYPAL_CLIENT_SECRET="pp_secret", PAYPAL_ENABLED=True)


def sign(order_id, payment_id):
    return hmac.new(SECRET.encode(), f"{order_id}|{payment_id}".encode(), hashlib.sha256).hexdigest()


def make_order(provider="razorpay", status=TestOrder.CREATED, order_id="order_1", email="a@example.com"):
    inr = provider == "razorpay"
    return TestOrder.objects.create(
        email=email, phone="+919876543210", provider=provider,
        currency="INR" if inr else "USD", amount_minor=9900 if inr else 299,
        provider_order_id=order_id, status=status,
    )


class MailMixin:
    def setUp(self):
        super().setUp()
        cache.clear()
        patcher = mock.patch("iqtest.emailer.send_message")
        self.mail = patcher.start()
        self.addCleanup(patcher.stop)


class PriceAndCountryTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_prices(self):
        inr, usd = orders.price_for("IN"), orders.price_for("INTL")
        self.assertEqual((inr["provider"], inr["currency"], inr["amount_minor"], inr["display"]), ("razorpay", "INR", 9900, "\u20b999"))
        self.assertEqual((usd["provider"], usd["currency"], usd["amount_minor"], usd["display"]), ("razorpay", "USD", 299, "$2.99"))
        with override_settings(INTERNATIONAL_PROVIDER="paypal"):
            self.assertEqual(orders.price_for("INTL")["provider"], "paypal")

    def test_client_ip_is_the_first_forwarded_address(self):
        request = RequestFactory().get("/", HTTP_X_FORWARDED_FOR="8.8.8.8, 10.0.0.1", REMOTE_ADDR="127.0.0.1")
        self.assertEqual(geo.client_ip(request), "8.8.8.8")
        self.assertEqual(geo.client_ip(RequestFactory().get("/", REMOTE_ADDR="1.1.1.1")), "1.1.1.1")

    @override_settings(FORCE_COUNTRY="US")
    def test_forced_country_outside_india_is_international(self):
        self.assertEqual(geo.region(RequestFactory().get("/")), "INTL")

    @override_settings(FORCE_COUNTRY="IN")
    def test_forced_india(self):
        self.assertEqual(geo.region(RequestFactory().get("/")), "IN")

    def test_private_or_unknown_address_counts_as_india_without_a_lookup(self):
        with mock.patch("payments.geo._lookup") as lookup:
            self.assertEqual(geo.region(RequestFactory().get("/", REMOTE_ADDR="127.0.0.1")), "IN")
            lookup.assert_not_called()

    def test_lookup_decides_and_is_cached(self):
        request = RequestFactory().get("/", HTTP_X_FORWARDED_FOR="8.8.4.4")
        with mock.patch("payments.geo._lookup", return_value="GB") as lookup:
            self.assertEqual(geo.region(request), "INTL")
            self.assertEqual(geo.region(request), "INTL")
            self.assertEqual(lookup.call_count, 1)

    def test_failed_lookup_counts_as_india(self):
        request = RequestFactory().get("/", HTTP_X_FORWARDED_FOR="8.8.4.4")
        with mock.patch("payments.geo._lookup", return_value=None):
            self.assertEqual(geo.region(request), "IN")


@override_settings(**ON)
class PayPageTests(MailMixin, TestCase):
    def post(self, **data):
        form = {"email": "Asha@Example.com", "phone": "+91 98765 43210"}
        form.update(data)
        return self.client.post(reverse("pay"), form)

    def test_page_shows_the_rupee_price(self):
        r = self.client.get(reverse("pay"))
        self.assertContains(r, "\u20b999")
        self.assertContains(r, "Continue to pay")

    @override_settings(API_CHECKOUT_ENABLED=False)
    def test_closed_until_razorpay_is_set_up(self):
        r = self.client.get(reverse("pay"))
        self.assertContains(r, "not open yet")
        self.assertNotContains(r, "Continue to pay")
        self.assertEqual(self.post().status_code, 200)
        self.assertEqual(TestOrder.objects.count(), 0)

    def test_post_saves_the_order_and_opens_razorpay_at_the_server_price(self):
        with mock.patch("payments.views.razorpay.create_order", return_value={"id": "order_abc"}) as create:
            r = self.post()
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "order_abc")
        self.assertEqual(create.call_args.args[0], 9900)
        order = TestOrder.objects.get()
        self.assertEqual((order.email, order.phone), ("asha@example.com", "+919876543210"))
        self.assertEqual((order.provider, order.currency, order.amount_minor), ("razorpay", "INR", 9900))
        self.assertEqual((order.provider_order_id, order.status), ("order_abc", TestOrder.CREATED))
        options = r.context["options"]
        self.assertEqual(options["prefill"], {"email": "asha@example.com", "contact": "+919876543210"})
        self.assertEqual(options["amount"], 9900)

    def test_price_cannot_be_chosen_by_the_browser(self):
        with mock.patch("payments.views.razorpay.create_order", return_value={"id": "order_abc"}) as create:
            self.post(amount="1", price="1")
        self.assertEqual(create.call_args.args[0], 9900)

    def test_bad_phone_or_email_saves_nothing(self):
        self.assertContains(self.post(phone="abc"), "valid phone number")
        self.assertContains(self.post(email="nope"), "valid email")
        self.assertEqual(TestOrder.objects.count(), 0)

    def test_razorpay_failure_leaves_no_order(self):
        with mock.patch("payments.views.razorpay.create_order", side_effect=razorpay.RazorpayError("down")):
            r = self.post()
        self.assertContains(r, "couldn&#x27;t start the payment")
        self.assertEqual(TestOrder.objects.count(), 0)

    @override_settings(FORCE_COUNTRY="US", INTERNATIONAL_PROVIDER="paypal", **PAYPAL_ON)
    def test_outside_india_pays_in_dollars_with_paypal(self):
        self.assertContains(self.client.get(reverse("pay")), "$2.99")
        r = self.post()
        self.assertContains(r, "paypal-button-container")
        self.assertContains(r, "pp_client")
        order = TestOrder.objects.get()
        self.assertEqual((order.provider, order.currency, order.amount_minor), ("paypal", "USD", 299))

    def test_outside_india_pays_in_dollars_with_razorpay_by_default(self):
        with override_settings(FORCE_COUNTRY="US"):
            self.assertContains(self.client.get(reverse("pay")), "$2.99")
            with mock.patch("payments.views.razorpay.create_order", return_value={"id": "order_usd"}) as create:
                r = self.post()
        self.assertContains(r, "order_usd")
        self.assertEqual(create.call_args.args[0], 299)
        self.assertEqual(create.call_args.kwargs["currency"], "USD")
        order = TestOrder.objects.get()
        self.assertEqual((order.provider, order.currency, order.amount_minor), ("razorpay", "USD", 299))
        self.assertEqual(r.context["options"]["currency"], "USD")

    @override_settings(FORCE_COUNTRY="US", INTERNATIONAL_PROVIDER="paypal")
    def test_outside_india_is_closed_until_paypal_is_set_up(self):
        self.assertContains(self.client.get(reverse("pay")), "not open yet")
        self.post()
        self.assertEqual(TestOrder.objects.count(), 0)


@override_settings(**ON)
class RazorpayConfirmTests(MailMixin, TestCase):
    def confirm(self, order_id="order_1", payment_id="pay_1", signature=None):
        return self.client.post(
            reverse("razorpay_confirm"),
            {
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": sign(order_id, payment_id) if signature is None else signature,
            },
        )

    def test_good_signature_marks_paid_emails_the_link_and_opens_the_test(self):
        order = make_order()
        r = self.confirm()
        self.assertRedirects(r, reverse("start_test", args=[order.token]), fetch_redirect_response=False)
        order.refresh_from_db()
        self.assertEqual((order.status, order.provider_payment_id), (TestOrder.PAID, "pay_1"))
        self.assertIsNotNone(order.paid_at)
        self.assertEqual(self.mail.call_count, 1)
        to, subject, text, html = self.mail.call_args.args
        self.assertEqual(to, "a@example.com")
        self.assertIn(f"https://example.test/iqcheck/t/{order.token}/", text)

    def test_bad_signature_adds_nothing(self):
        order = make_order()
        r = self.confirm(signature="forged")
        self.assertRedirects(r, reverse("order_status", args=[order.token]), fetch_redirect_response=False)
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.CREATED)
        self.mail.assert_not_called()

    def test_unknown_order_is_rejected(self):
        self.assertRedirects(self.confirm(order_id="order_nope"), reverse("pay"), fetch_redirect_response=False)

    def test_paying_twice_emails_once(self):
        order = make_order()
        self.assertTrue(orders.mark_paid(order.pk, "pay_1"))
        self.assertFalse(orders.mark_paid(order.pk, "pay_2"))
        order.refresh_from_db()
        self.assertEqual(order.provider_payment_id, "pay_1")
        self.assertEqual(self.mail.call_count, 1)

    def test_email_failure_does_not_undo_the_payment(self):
        self.mail.side_effect = RuntimeError("down")
        order = make_order()
        self.assertTrue(orders.mark_paid(order.pk, "pay_1"))
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.PAID)

    def test_confirm_page_cannot_be_opened_by_get(self):
        self.assertEqual(self.client.get(reverse("razorpay_confirm")).status_code, 405)


@override_settings(**ON)
class StatusAndRecoveryTests(MailMixin, TestCase):
    def test_lost_confirmation_is_recovered_from_razorpay(self):
        order = make_order()
        found = {"id": "pay_9", "amount": 9900, "currency": "INR", "status": "captured"}
        with mock.patch("payments.views.razorpay.captured_payment_for_order", return_value=found):
            r = self.client.get(reverse("order_status", args=[order.token]))
        self.assertRedirects(r, reverse("start_test", args=[order.token]), fetch_redirect_response=False)
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.PAID)

    def test_unpaid_order_is_not_released(self):
        order = make_order()
        with mock.patch("payments.views.razorpay.captured_payment_for_order", return_value=None):
            r = self.client.get(reverse("order_status", args=[order.token]))
        self.assertContains(r, "received your payment yet")
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.CREATED)

    def test_wrong_amount_is_not_released(self):
        order = make_order()
        found = {"id": "pay_9", "amount": 100, "currency": "INR"}
        with mock.patch("payments.views.razorpay.captured_payment_for_order", return_value=found):
            self.client.get(reverse("order_status", args=[order.token]))
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.CREATED)

    def test_paid_order_goes_straight_to_the_test(self):
        order = make_order(status=TestOrder.PAID)
        r = self.client.get(reverse("order_status", args=[order.token]))
        self.assertRedirects(r, reverse("start_test", args=[order.token]), fetch_redirect_response=False)


@override_settings(**ON)
class WebhookTests(MailMixin, TestCase):
    def hook(self, order_id="order_1", amount=9900, event="payment.captured", secret=WEBHOOK):
        body = json.dumps(
            {"event": event, "payload": {"payment": {"entity": {"id": "pay_1", "order_id": order_id, "amount": amount}}}}
        ).encode()
        signature = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
        return self.client.post(
            reverse("razorpay_webhook"), data=body, content_type="application/json", HTTP_X_RAZORPAY_SIGNATURE=signature
        )

    def test_webhook_marks_paid_once_and_emails_once(self):
        order = make_order()
        self.assertEqual(self.hook().status_code, 200)
        self.hook()
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.PAID)
        self.assertEqual(self.mail.call_count, 1)

    def test_bad_signature_wrong_amount_and_other_events_are_ignored(self):
        order = make_order()
        self.assertEqual(self.hook(secret="wrong").status_code, 400)
        self.hook(amount=100)
        self.hook(event="payment.failed")
        self.hook(order_id="order_unknown")
        order.refresh_from_db()
        self.assertEqual(order.status, TestOrder.CREATED)

    @override_settings(INDIA_PAYMENT="button")
    def test_india_button_flow_asks_for_email_and_phone_before_showing_the_button(self):
        r = self.client.get(reverse("pay"))
        self.assertContains(r, "Continue to pay")
        self.assertNotContains(r, "payment-button.js")
        r = self.client.post(reverse("pay"), {"email": "Asha@Example.com", "phone": "+919876543210"})
        self.assertContains(r, "payment-button.js")
        self.assertContains(r, "pl_UALFu4uA330fj3")
        self.assertContains(r, "asha@example.com")
        order = TestOrder.objects.get()
        self.assertEqual((order.provider, order.currency, order.amount_minor, order.status), ("razorpay", "INR", 9900, TestOrder.CREATED))
        self.assertIsNone(order.provider_order_id)

    @override_settings(INDIA_PAYMENT="button")
    def test_bad_details_do_not_show_the_button(self):
        r = self.client.post(reverse("pay"), {"email": "nope", "phone": "abc"})
        self.assertNotContains(r, "payment-button.js")
        self.assertEqual(TestOrder.objects.count(), 0)

    def test_button_payment_settles_the_order_started_on_the_pay_page(self):
        order = TestOrder.objects.create(
            email="buyer@example.com", phone="+919800000000", provider="razorpay", currency="INR", amount_minor=9900
        )
        self.button_hook(email="Buyer@Example.com")
        self.button_hook(email="Buyer@Example.com")
        order.refresh_from_db()
        self.assertEqual((order.status, order.provider_order_id), (TestOrder.PAID, "order_btn1"))
        self.assertEqual(order.phone, "+919800000000")
        self.assertEqual(TestOrder.objects.count(), 1)
        self.assertEqual(self.mail.call_count, 1)

    def button_hook(self, **entity):
        data = {"id": "pay_btn1", "order_id": "order_btn1", "amount": 9900, "currency": "INR",
                "status": "captured", "email": "buyer@example.com", "contact": "+919800000000"}
        data.update(entity)
        body = json.dumps({"event": "payment.captured", "payload": {"payment": {"entity": data}}}).encode()
        signature = hmac.new(WEBHOOK.encode(), body, hashlib.sha256).hexdigest()
        return self.client.post(
            reverse("razorpay_webhook"), data=body, content_type="application/json", HTTP_X_RAZORPAY_SIGNATURE=signature
        )

    def test_payment_button_payment_creates_paid_order_and_emails_once(self):
        self.assertEqual(self.button_hook().status_code, 200)
        self.button_hook()
        order = TestOrder.objects.get(provider_order_id="order_btn1")
        self.assertEqual(order.status, TestOrder.PAID)
        self.assertEqual(order.email, "buyer@example.com")
        self.assertEqual(self.mail.call_count, 1)

    def test_payment_button_payment_with_wrong_amount_or_no_email_is_ignored(self):
        self.button_hook(amount=17900)
        self.button_hook(email="")
        self.button_hook(currency="USD")
        self.assertEqual(TestOrder.objects.count(), 0)
        self.assertEqual(self.mail.call_count, 0)


CAPTURE_OK = {
    "status": "COMPLETED",
    "purchase_units": [
        {"payments": {"captures": [{"id": "CAP1", "status": "COMPLETED", "amount": {"value": "2.99", "currency_code": "USD"}}]}}
    ],
}


def capture_with(value="2.99", currency="USD", status="COMPLETED"):
    data = json.loads(json.dumps(CAPTURE_OK))
    capture = data["purchase_units"][0]["payments"]["captures"][0]
    capture["amount"] = {"value": value, "currency_code": currency}
    capture["status"] = status
    return data


@override_settings(FORCE_COUNTRY="US", INTERNATIONAL_PROVIDER="paypal", SITE_URL="https://example.test", **PAYPAL_ON)
class PayPalTests(MailMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.order = make_order(provider="paypal", order_id=None, email="sam@example.com")

    def create(self):
        return self.client.post(reverse("paypal_create", args=[self.order.token]))

    def capture(self, order_id="PP1", data=None):
        with mock.patch("payments.views.paypal.capture_order", return_value=data or capture_with()):
            return self.client.post(reverse("paypal_capture", args=[self.order.token]), {"order_id": order_id})

    def test_create_uses_the_server_price_and_remembers_the_order(self):
        with mock.patch("payments.views.paypal.create_order", return_value={"id": "PP1"}) as create:
            r = self.create()
        self.assertEqual(r.json(), {"id": "PP1"})
        self.assertEqual(create.call_args.args[0].amount_minor, 299)
        self.order.refresh_from_db()
        self.assertEqual(self.order.provider_order_id, "PP1")

    def test_create_failure_is_reported(self):
        with mock.patch("payments.views.paypal.create_order", side_effect=paypal.PayPalError("down")):
            self.assertEqual(self.create().status_code, 502)

    def test_capture_unlocks_the_test_and_emails_the_link(self):
        self.order.provider_order_id = "PP1"
        self.order.save()
        r = self.capture()
        self.assertEqual(r.json(), {"redirect": reverse("start_test", args=[self.order.token])})
        self.order.refresh_from_db()
        self.assertEqual((self.order.status, self.order.provider_payment_id), (TestOrder.PAID, "CAP1"))
        self.assertEqual(self.mail.call_count, 1)

    def test_wrong_amount_currency_or_status_unlocks_nothing(self):
        self.order.provider_order_id = "PP1"
        self.order.save()
        for data in (capture_with("0.01"), capture_with(currency="EUR"), capture_with(status="PENDING"), {"status": "APPROVED"}):
            self.assertEqual(self.capture(data=data).status_code, 400)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, TestOrder.CREATED)

    def test_someone_elses_paypal_order_is_refused(self):
        self.order.provider_order_id = "PP1"
        self.order.save()
        self.assertEqual(self.capture(order_id="OTHER").status_code, 400)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, TestOrder.CREATED)

    def test_capture_error_is_reported(self):
        self.order.provider_order_id = "PP1"
        self.order.save()
        with mock.patch("payments.views.paypal.capture_order", side_effect=paypal.PayPalError("down")):
            r = self.client.post(reverse("paypal_capture", args=[self.order.token]), {"order_id": "PP1"})
        self.assertEqual(r.status_code, 502)

    def test_completed_capture_helper(self):
        self.assertEqual(paypal.completed_capture(CAPTURE_OK), ("CAP1", 299, "USD"))
        self.assertIsNone(paypal.completed_capture({}))


class SignatureTests(TestCase):
    @override_settings(RAZORPAY_KEY_SECRET=SECRET, RAZORPAY_WEBHOOK_SECRET=WEBHOOK)
    def test_signatures(self):
        self.assertTrue(razorpay.verify_payment_signature("o", "p", sign("o", "p")))
        self.assertFalse(razorpay.verify_payment_signature("o", "p", sign("o", "other")))
        self.assertFalse(razorpay.verify_payment_signature("o", "p", ""))
        body = b"{}"
        good = hmac.new(WEBHOOK.encode(), body, hashlib.sha256).hexdigest()
        self.assertTrue(razorpay.verify_webhook_signature(body, good))
        self.assertFalse(razorpay.verify_webhook_signature(body, "bad"))


class AdAndPolicyTests(TestCase):
    @override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456", ADSENSE_SLOT="999")
    def test_ads_on_home_but_not_on_payment_or_test_pages(self):
        self.assertContains(self.client.get("/iqcheck/"), "adsbygoogle.js?client=ca-pub-1234567890123456")
        self.assertNotContains(self.client.get(reverse("pay")), "adsbygoogle.js")

    def test_no_ads_without_client_id(self):
        self.assertNotContains(self.client.get("/iqcheck/"), "adsbygoogle")

    @override_settings(ADSENSE_CLIENT="ca-pub-1234567890123456")
    def test_ads_txt(self):
        r = self.client.get("/ads.txt")
        self.assertContains(r, "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0")

    def test_policy_pages_open_and_describe_the_new_flow(self):
        for name in ("privacy", "terms", "refunds", "contact"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        self.assertContains(self.client.get(reverse("terms")), "There is no free test")
