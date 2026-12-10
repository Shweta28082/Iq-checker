import json
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile

from .models import TestAttempt
from .questions import QUESTION_BANK, QUESTIONS_BY_ID
from .scoring import band_for

User = get_user_model()


class BankTests(TestCase):
    def test_bank_is_valid(self):
        self.assertEqual(len(QUESTION_BANK), 234)
        self.assertEqual(len({q["id"] for q in QUESTION_BANK}), 234)
        for q in QUESTION_BANK:
            self.assertTrue(0 <= q["answer"] < len(q["options"]))
            self.assertIn(q["level"], range(1, 6))


class AgeFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(username="u1", first_name="Asha")
        Profile.objects.create(user=self.user, phone="+919876543210")  # no date of birth needed
        self.client.force_login(self.user)

    def start(self, group):
        return self.client.post(reverse("test_intro"), {"group": group})

    def finish(self):
        ids = self.client.session["iq_test"]["question_ids"]
        self.client.post(reverse("take_test"), {f"q_{i}": QUESTIONS_BY_ID[i]["answer"] for i in ids})
        return ids

    def test_dropdown_has_four_groups(self):
        r = self.client.get(reverse("test_intro"))
        for label in ("8–11 years", "12–15 years", "16–19 years", "Above 19"):
            self.assertContains(r, label)
        self.assertContains(r, "<select")

    def test_group_asked_before_test(self):
        self.assertRedirects(self.client.get(reverse("take_test")), reverse("test_intro"))
        self.assertEqual(self.start("").status_code, 200)
        self.assertEqual(self.start("5-7").status_code, 200)
        self.assertRedirects(self.start("20+"), reverse("take_test"))

    def test_difficulty_grows_with_group(self):
        def avg(group):
            self.start(group)
            ids = self.client.session["iq_test"]["question_ids"]
            return sum(QUESTIONS_BY_ID[i]["level"] for i in ids) / len(ids)
        a, b, c, d = avg("8-11"), avg("12-15"), avg("16-19"), avg("20+")
        self.assertTrue(a < b < c < d, (a, b, c, d))

    def test_answers_are_saved_as_you_go_and_scored_when_time_runs_out(self):
        self.start("8-11")
        ids = self.client.session["iq_test"]["question_ids"]
        right = {i: QUESTIONS_BY_ID[i]["answer"] for i in ids[:5]}
        r = self.client.post(reverse("save_answers"), {"answers": json.dumps(right)})
        self.assertEqual(r.status_code, 204)
        # Time ran out and the page was reloaded blank: the form arrives with no answers
        self.client.post(reverse("take_test"), {})
        attempt = TestAttempt.objects.get()
        self.assertEqual(attempt.score, 5)

    def test_saved_answers_come_back_ticked_after_reload(self):
        self.start("8-11")
        ids = self.client.session["iq_test"]["question_ids"]
        self.client.post(reverse("save_answers"), {"answers": json.dumps({ids[0]: 0})})
        self.assertContains(self.client.get(reverse("take_test")), "checked")

    def test_save_ignores_unknown_questions_and_bad_options(self):
        self.start("8-11")
        ids = self.client.session["iq_test"]["question_ids"]
        bad = {"q999999": 0, ids[0]: 99, ids[1]: "x", ids[2]: 1}
        self.client.post(reverse("save_answers"), {"answers": json.dumps(bad)})
        self.assertEqual(self.client.session["iq_test"]["answers"], {ids[2]: 1})

    def test_posted_answer_beats_saved_one(self):
        self.start("8-11")
        ids = self.client.session["iq_test"]["question_ids"]
        right = QUESTIONS_BY_ID[ids[0]]["answer"]
        wrong = (right + 1) % len(QUESTIONS_BY_ID[ids[0]]["options"])
        self.client.post(reverse("save_answers"), {"answers": json.dumps({ids[0]: wrong})})
        self.client.post(reverse("take_test"), {f"q_{ids[0]}": right})
        self.assertEqual(TestAttempt.objects.get().score, 1)

    def test_submit_saves_result(self):
        self.start("8-11")
        self.finish()
        attempt = TestAttempt.objects.get()
        self.assertEqual((attempt.score, attempt.age_group), (12, "8-11"))
        self.assertEqual(attempt.age_group_label, "8–11 years")
        self.assertEqual(self.client.get(reverse("result", args=[attempt.pk])).status_code, 200)

    def test_no_question_repeats_across_tests(self):
        seen = set()
        for _ in range(3):
            self.start("20+")
            ids = self.client.session["iq_test"]["question_ids"]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertFalse(seen & set(ids), "question repeated")
            seen |= set(ids)
            self.finish()
