import json
import uuid
from unittest import mock

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import NoReverseMatch, reverse

from payments.models import TestOrder

from . import emailer
from .questions import QUESTION_BANK, QUESTIONS_BY_ID


class BankTests(TestCase):
    def test_bank_is_valid(self):
        self.assertEqual(len(QUESTION_BANK), 334)
        self.assertEqual(len({q["id"] for q in QUESTION_BANK}), 334)
        for q in QUESTION_BANK:
            self.assertTrue(0 <= q["answer"] < len(q["options"]))
            self.assertIn(q["level"], range(1, 6))



def paid_order(email="a@example.com", **extra):
    return TestOrder.objects.create(
        email=email, phone="+919876543210", provider="razorpay", currency="INR",
        amount_minor=9900, status=TestOrder.PAID, **extra,
    )


@override_settings(FORCE_COUNTRY="IN", SITE_URL="https://example.test")
class TestFlowTests(TestCase):
    def setUp(self):
        cache.clear()
        patcher = mock.patch("iqtest.emailer.send_message")
        self.mail = patcher.start()
        self.addCleanup(patcher.stop)
        self.order = paid_order()

    def start(self, order=None):
        order = order or self.order
        self.client.post(reverse("start_test", args=[order.token]))
        order.refresh_from_db()
        return order.question_ids

    def right_answers(self, ids):
        return {f"q_{i}": QUESTIONS_BY_ID[i]["answer"] for i in ids}

    def test_unpaid_link_goes_to_the_payment_status_page(self):
        order = TestOrder.objects.create(
            email="b@example.com", phone="+911234567890", provider="razorpay", currency="INR", amount_minor=9900
        )
        for name in ("start_test", "take_test"):
            r = self.client.get(reverse(name, args=[order.token]))
            self.assertRedirects(r, reverse("order_status", args=[order.token]), fetch_redirect_response=False)

    def test_unknown_link_is_404(self):
        self.assertEqual(self.client.get(reverse("start_test", args=[uuid.uuid4()])).status_code, 404)

    def test_intro_has_rules_and_start_button_but_no_age_dropdown(self):
        r = self.client.get(reverse("start_test", args=[self.order.token]))
        self.assertContains(r, "Start test")
        self.assertNotContains(r, "<select")

    def test_start_gives_the_hard_adult_set(self):
        ids = self.start()
        self.assertEqual(len(ids), 12)
        self.assertGreater(sum(QUESTIONS_BY_ID[i]["level"] for i in ids) / len(ids), 4.5)

    def test_take_test_before_starting_goes_to_intro(self):
        r = self.client.get(reverse("take_test", args=[self.order.token]))
        self.assertRedirects(r, reverse("start_test", args=[self.order.token]), fetch_redirect_response=False)

    def test_timer_starts_once(self):
        self.start()
        url = reverse("take_test", args=[self.order.token])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.order.refresh_from_db()
        first = self.order.started_at
        self.assertIsNotNone(first)
        self.client.get(url)
        self.order.refresh_from_db()
        self.assertEqual(self.order.started_at, first)

    def test_started_test_resumes_from_the_emailed_link(self):
        self.start()
        self.client.get(reverse("take_test", args=[self.order.token]))
        r = self.client.get(reverse("start_test", args=[self.order.token]))
        self.assertRedirects(r, reverse("take_test", args=[self.order.token]), fetch_redirect_response=False)

    def test_answers_are_saved_as_you_go_and_scored_when_time_runs_out(self):
        ids = self.start()
        right = {i: QUESTIONS_BY_ID[i]["answer"] for i in ids[:5]}
        r = self.client.post(reverse("save_answers", args=[self.order.token]), {"answers": json.dumps(right)})
        self.assertEqual(r.status_code, 204)
        # Time ran out and the page was reloaded blank: the form arrives with no answers
        r = self.client.post(reverse("take_test", args=[self.order.token]), {})
        self.assertRedirects(r, reverse("result", args=[self.order.token]), fetch_redirect_response=False)
        self.order.refresh_from_db()
        self.assertEqual(self.order.score, 5)
        self.assertEqual(self.order.total_questions, 12)
        self.assertIsNotNone(self.order.iq_score)

    def test_saved_answers_come_back_ticked_after_a_reload(self):
        ids = self.start()
        right = {i: QUESTIONS_BY_ID[i]["answer"] for i in ids[:3]}
        self.client.post(reverse("save_answers", args=[self.order.token]), {"answers": json.dumps(right)})
        r = self.client.get(reverse("take_test", args=[self.order.token]))
        self.assertContains(r, " checked>", count=3)
        self.assertEqual(r.context["answered_count"], 3)

    def test_bad_ids_and_options_are_ignored_when_saving(self):
        ids = self.start()
        junk = {"nope": 1, ids[0]: 99, ids[1]: True, ids[2]: 0}
        self.client.post(reverse("save_answers", args=[self.order.token]), {"answers": json.dumps(junk)})
        self.order.refresh_from_db()
        self.assertEqual(self.order.saved_answers, {ids[2]: 0})

    def test_posted_answer_beats_saved_answer(self):
        ids = self.start()
        q = QUESTIONS_BY_ID[ids[0]]
        wrong = (q["answer"] + 1) % len(q["options"])
        self.client.post(reverse("save_answers", args=[self.order.token]), {"answers": json.dumps({ids[0]: wrong})})
        self.client.post(reverse("take_test", args=[self.order.token]), {f"q_{ids[0]}": q["answer"]})
        self.order.refresh_from_db()
        self.assertEqual(self.order.score, 1)

    def test_finishing_saves_the_result_and_shows_it(self):
        ids = self.start()
        self.client.post(reverse("take_test", args=[self.order.token]), self.right_answers(ids))
        self.order.refresh_from_db()
        self.assertEqual((self.order.score, self.order.total_questions), (12, 12))
        self.assertEqual(len(self.order.review), 12)
        r = self.client.get(reverse("result", args=[self.order.token]))
        self.assertContains(r, str(self.order.iq_score))
        self.assertEqual(self.client.get(reverse("start_test", args=[self.order.token])).status_code, 302)

    def test_result_is_emailed_to_the_address_that_paid(self):
        ids = self.start()
        self.client.post(reverse("take_test", args=[self.order.token]), self.right_answers(ids))
        self.assertEqual(self.mail.call_count, 1)
        to, subject, text, html = self.mail.call_args.args
        self.assertEqual(to, "a@example.com")
        self.assertTrue(subject.startswith("Your IQ score: "))
        self.order.refresh_from_db()
        self.assertIn(str(self.order.iq_score), subject)
        self.assertIn("https://example.test/iqcheck/r/", text)
        self.assertTrue(self.order.result_emailed)

    def test_a_failed_email_does_not_lose_the_result(self):
        self.mail.side_effect = emailer.EmailSendError("down")
        ids = self.start()
        r = self.client.post(reverse("take_test", args=[self.order.token]), self.right_answers(ids))
        self.assertRedirects(r, reverse("result", args=[self.order.token]), fetch_redirect_response=False)
        self.order.refresh_from_db()
        self.assertEqual(self.order.score, 12)
        self.assertFalse(self.order.result_emailed)

    def test_result_before_finishing_goes_to_the_test(self):
        r = self.client.get(reverse("result", args=[self.order.token]))
        self.assertRedirects(r, reverse("start_test", args=[self.order.token]), fetch_redirect_response=False)

    def test_no_question_repeats_for_the_same_email(self):
        seen = set()
        for _ in range(3):
            order = paid_order()
            ids = self.start(order)
            self.assertEqual(len(ids), len(set(ids)))
            self.assertFalse(seen & set(ids), "question repeated")
            seen |= set(ids)
            self.client.post(reverse("take_test", args=[order.token]), self.right_answers(ids))

    def test_emails_with_different_case_count_as_the_same_person(self):
        first_ids = self.start(paid_order(email="Sam@Example.com"))
        second_ids = self.start(paid_order(email="sam@example.com"))
        self.assertFalse(set(first_ids) & set(second_ids))


class EmailTextTests(TestCase):
    def test_result_email_lists_every_answer(self):
        order = paid_order(
            score=1, total_questions=2, iq_score=101, category="Average", time_taken_seconds=75,
            review=[
                {"id": "q1", "question": "2+2?", "your_answer": "4", "correct_answer": "4", "is_correct": True},
                {"id": "q2", "question": "3+3?", "your_answer": None, "correct_answer": "6", "is_correct": False},
            ],
        )
        subject, text, html = emailer.build_result_email(order, "https://example.test/iqcheck/r/x/")
        self.assertEqual(subject, "Your IQ score: 101 (Average)")
        for needle in ("2+2?", "Not answered", "Correct answer: 6", "1m 15s", "https://example.test/iqcheck/r/x/"):
            self.assertIn(needle, text)
        self.assertIn("3+3?", html)

    def test_payment_email_has_the_link(self):
        subject, text, html = emailer.build_payment_email(paid_order(), "https://example.test/iqcheck/t/abc/")
        self.assertIn("https://example.test/iqcheck/t/abc/", text)
        self.assertIn("https://example.test/iqcheck/t/abc/", html)


class SiteLayoutTests(TestCase):
    """The company site is at the root; the IQ Checker lives under /iqcheck/. No login."""

    def setUp(self):
        cache.clear()

    def test_app_urls_are_under_iqcheck(self):
        self.assertEqual(reverse("home"), "/iqcheck/")
        self.assertEqual(reverse("pay"), "/iqcheck/pay/")

    def test_there_is_no_login_or_signup(self):
        for name in ("login", "signup", "dashboard", "pricing", "profile"):
            with self.assertRaises(NoReverseMatch):
                reverse(name)

    def test_ads_txt_stays_at_the_root(self):
        self.assertEqual(reverse("ads_txt_root"), "/ads.txt")

    def test_home_has_no_steps_and_no_login_buttons(self):
        r = self.client.get("/iqcheck/")
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "How it works")
        self.assertNotContains(r, "Log in")
        self.assertNotContains(r, "Sign up")
        self.assertContains(r, "Take the test")

    @override_settings(FORCE_COUNTRY="IN")
    def test_home_shows_rupees_in_india(self):
        self.assertContains(self.client.get("/iqcheck/"), "\u20b999")

    @override_settings(FORCE_COUNTRY="US")
    def test_home_shows_dollars_abroad(self):
        self.assertContains(self.client.get("/iqcheck/"), "$2.99")

    def test_root_serves_company_site(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Goodlance Solutions", b"".join(response.streaming_content))

    def test_payment_success_page_is_served(self):
        response = self.client.get("/payment-success.html")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Thank you for the payment", b"".join(response.streaming_content))
