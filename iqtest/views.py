import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Max
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from payments.credits import balance, spend_credit

from .forms import AgeGroupForm
from .models import TestAttempt
from .questions import QUESTIONS_BY_ID, QUESTIONS_PER_TEST, select_questions
from .scoring import (
    AGE_BANDS,
    REPRESENTATIVE_AGE,
    ALL_GROUP_LABELS,
    BAND_DIFFICULTY,
    band_for,
    calculate_iq,
    iq_category,
)

# The test in progress lives in the session: {"age", "question_ids", "started_at"}
SESSION_TEST_KEY = "iq_test"


def home(request):
    return render(request, "iqtest/home.html")


def legal_page(template):
    def view(request):
        return render(request, template)
    return view


def ads_txt(request):
    """Google AdSense checks this file to confirm the site is allowed to show your ads."""
    client = settings.ADSENSE_CLIENT
    if not client.startswith("ca-pub-"):
        return HttpResponse("", content_type="text/plain")
    line = f"google.com, pub-{client[len('ca-pub-'):]}, DIRECT, f08c47fec0942fa0\n"
    return HttpResponse(line, content_type="text/plain")


@login_required
def dashboard(request):
    # Only THIS user's attempts — every user gets their own dashboard.
    attempts = request.user.attempts.all()
    stats = attempts.aggregate(best=Max("iq_score"), average=Avg("iq_score"), count=Count("id"))
    latest = attempts.first()

    recent = list(attempts[:10])[::-1]  # oldest → newest for the chart
    chart_data = {
        "labels": [a.created_at.strftime("%d %b") for a in recent],
        "iq": [a.iq_score for a in recent],
    }
    return render(
        request,
        "iqtest/dashboard.html",
        {
            "attempts": attempts,
            "stats": stats,
            "latest": latest,
                        "chart_data": chart_data,
        },
    )


@login_required
def test_intro(request):
    """Ask the user's age, then pick questions of the right difficulty."""
    last = request.user.attempts.first()
    initial = {"group": last.age_group} if last and last.age_group in REPRESENTATIVE_AGE else {}
    form = AgeGroupForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        group = form.cleaned_data["group"]
        age = REPRESENTATIVE_AGE[group]
        if not spend_credit(request.user):
            messages.info(request, "You've used your free test. Pick a pack to keep going.")
            return redirect("pricing")
        # Every question this user has ever answered, most recent first — never shown again
        seen_ids = []
        for attempt in request.user.attempts.all():
            seen_ids += [item["id"] for item in attempt.answers if item.get("id")]
        questions = select_questions(band_for(age)[4], seen_ids=seen_ids)
        request.session[SESSION_TEST_KEY] = {
            "age": age,
            "question_ids": [q["id"] for q in questions],
            "started_at": None,  # set when the questions are first shown
        }
        return redirect("take_test")

    bands = [
        {"label": label, "difficulty": BAND_DIFFICULTY[key]}
        for key, label, *_ in AGE_BANDS
    ]
    return render(
        request,
        "iqtest/test_intro.html",
        {
            "form": form,
            "bands": bands,
            "question_count": QUESTIONS_PER_TEST,
            "time_limit": settings.IQ_TEST_TIME_LIMIT_MINUTES,
            "tests_left": balance(request.user) if settings.PAYMENTS_ENABLED and not request.user.is_staff else None,
        },
    )


@login_required
def take_test(request):
    test = request.session.get(SESSION_TEST_KEY)
    if not test or not test.get("question_ids"):
        messages.info(request, "Enter your age to start the test.")
        return redirect("test_intro")

    age = test["age"]
    band_key, band_label, *_ = band_for(age)
    questions = [QUESTIONS_BY_ID[qid] for qid in test["question_ids"] if qid in QUESTIONS_BY_ID]
    if not questions:
        request.session.pop(SESSION_TEST_KEY, None)
        return redirect("test_intro")

    if request.method == "POST":
        correct = 0
        review = []
        for q in questions:
            raw = request.POST.get(f"q_{q['id']}")
            try:
                chosen = int(raw)
            except (TypeError, ValueError):
                chosen = None
            if chosen is not None and not 0 <= chosen < len(q["options"]):
                chosen = None

            is_correct = chosen == q["answer"]
            correct += int(is_correct)
            review.append(
                {
                    "id": q["id"],
                    "question": q["text"],
                    "your_answer": q["options"][chosen] if chosen is not None else None,
                    "correct_answer": q["options"][q["answer"]],
                    "is_correct": is_correct,
                }
            )

        started = test.get("started_at")
        time_taken = int(time.time() - started) if started else 0
        request.session.pop(SESSION_TEST_KEY, None)

        iq = calculate_iq(correct, len(questions), age)
        attempt = TestAttempt.objects.create(
            user=request.user,
            age_at_test=age,
            age_group=band_key,
            score=correct,
            total_questions=len(questions),
            iq_score=iq,
            category=iq_category(iq)[0],
            time_taken_seconds=time_taken,
            answers=review,
        )
        return redirect("result", pk=attempt.pk)

    # GET: start the timer (only the first time, so refreshing doesn't reset it)
    if not test.get("started_at"):
        test["started_at"] = time.time()
        request.session[SESSION_TEST_KEY] = test
    elapsed = int(time.time() - test["started_at"])
    remaining = max(0, settings.IQ_TEST_TIME_LIMIT_MINUTES * 60 - elapsed)

    # Correct answers are never sent to the browser
    display_questions = [
        {"id": q["id"], "text": q["text"], "options": list(enumerate(q["options"]))}
        for q in questions
    ]
    return render(
        request,
        "iqtest/take_test.html",
        {
            "questions": display_questions,
            "age": age,
            "age_group_label": band_label,
            "difficulty": BAND_DIFFICULTY[band_key],
            "time_limit_seconds": remaining,
        },
    )


@login_required
def result(request, pk):
    # user=request.user ensures nobody can view someone else's result (404 instead).
    attempt = get_object_or_404(TestAttempt, pk=pk, user=request.user)
    return render(
        request,
        "iqtest/result.html",
        {
            "attempt": attempt,
            "age_group_label": ALL_GROUP_LABELS.get(attempt.age_group, ""),
            "difficulty": BAND_DIFFICULTY.get(attempt.age_group, "Mixed"),
        },
    )


@login_required
def delete_attempt(request, pk):
    attempt = get_object_or_404(TestAttempt, pk=pk, user=request.user)
    if request.method == "POST":
        attempt.delete()
        messages.success(request, "Test attempt deleted.")
    return redirect("dashboard")
