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
        self.assertEqual(len(QUESTION_BANK), 100)
        self.assertEqual(len({q["id"] for q in QUESTION_BANK}), 100)
        for q in QUESTION_BANK:
            self.assertTrue(0 <= q["answer"] < len(q["options"]))
            self.assertIn(q["level"], range(1, 6))


class AgeFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(username="u1", first_name="Asha")
        Profile.objects.create(user=self.user, phone="+919876543210")  # no date of birth needed
        self.client.force_login(self.user)

    def start(self, age):
        return self.client.post(reverse("test_intro"), {"age": age})

    def test_age_is_asked_before_test(self):
        self.assertRedirects(self.client.get(reverse("take_test")), reverse("test_intro"))
        self.assertRedirects(self.start(30), reverse("take_test"))
        self.assertEqual(self.client.get(reverse("take_test")).status_code, 200)

    def test_invalid_age_rejected(self):
        self.assertEqual(self.start(3).status_code, 200)
        self.assertEqual(self.start(150).status_code, 200)

    def test_difficulty_grows_with_age(self):
        def avg_level(age):
            self.start(age)
            ids = self.client.session["iq_test"]["question_ids"]
            return sum(QUESTIONS_BY_ID[i]["level"] for i in ids) / len(ids)
        self.assertLess(avg_level(7), avg_level(14))
        self.assertLess(avg_level(14), avg_level(30))

    def test_submit_saves_result_for_entered_age(self):
        self.start(10)
        ids = self.client.session["iq_test"]["question_ids"]
        data = {f"q_{i}": QUESTIONS_BY_ID[i]["answer"] for i in ids}
        r = self.client.post(reverse("take_test"), data)
        attempt = TestAttempt.objects.get()
        self.assertRedirects(r, reverse("result", args=[attempt.pk]))
        self.assertEqual((attempt.age_at_test, attempt.score, attempt.age_group), (10, 12, band_for(10)[0]))

    def test_next_test_avoids_previous_questions(self):
        self.start(40)
        first = self.client.session["iq_test"]["question_ids"]
        self.client.post(reverse("take_test"), {})
        self.start(40)
        second = self.client.session["iq_test"]["question_ids"]
        self.assertLessEqual(len(set(first) & set(second)), 4)
