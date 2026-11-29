import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Max
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import get_profile

from .models import TestAttempt
from .questions import get_questions
from .scoring import AGE_GROUP_LABELS, age_group_for, calculate_iq, iq_category

SESSION_START_KEY = "iq_test_started_at"


def _require_profile(request):
    """Users need a date of birth before taking the test (e.g. superusers created via CLI)."""
    profile = get_profile(request.user)
    if profile is None:
        messages.info(request, "Please add your date of birth first — it's needed to age-adjust your IQ.")
    return profile


def home(request):
    return render(request, "iqtest/home.html")


@login_required
def dashboard(request):
    profile = _require_profile(request)
    if profile is None:
        return redirect("profile")

    # Only THIS user's attempts — every user gets their own dashboard.
    attempts = request.user.attempts.all()
    stats = attempts.aggregate(best=Max("iq_score"), average=Avg("iq_score"), count=Count("id"))
    latest = attempts.first()

    recent = list(attempts[:10])[::-1]  # oldest → newest for the chart
    chart_data = {
        "labels": [a.created_at.strftime("%d %b") for a in recent],
        "iq": [a.iq_score for a in recent],
    }

    group = age_group_for(profile.age)
    return render(
        request,
        "iqtest/dashboard.html",
        {
            "profile": profile,
            "age_group_label": AGE_GROUP_LABELS[group],
            "attempts": attempts,
            "stats": stats,
            "latest": latest,
            "chart_data": chart_data,
        },
    )


@login_required
def test_intro(request):
    profile = _require_profile(request)
    if profile is None:
        return redirect("profile")
    group = age_group_for(profile.age)
    return render(
        request,
        "iqtest/test_intro.html",
        {
            "profile": profile,
            "age_group_label": AGE_GROUP_LABELS[group],
            "question_count": len(get_questions(group)),
            "time_limit": settings.IQ_TEST_TIME_LIMIT_MINUTES,
        },
    )


@login_required
def take_test(request):
    profile = _require_profile(request)
    if profile is None:
        return redirect("profile")

    age = profile.age
    group = age_group_for(age)
    questions = get_questions(group)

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
                    "question": q["text"],
                    "your_answer": q["options"][chosen] if chosen is not None else None,
                    "correct_answer": q["options"][q["answer"]],
                    "is_correct": is_correct,
                }
            )

        started = request.session.pop(SESSION_START_KEY, None)
        time_taken = int(time.time() - started) if started else 0

        iq = calculate_iq(correct, len(questions), age)
        attempt = TestAttempt.objects.create(
            user=request.user,
            age_at_test=age,
            age_group=group,
            score=correct,
            total_questions=len(questions),
            iq_score=iq,
            category=iq_category(iq)[0],
            time_taken_seconds=time_taken,
            answers=review,
        )
        return redirect("result", pk=attempt.pk)

    # GET: start the timer and show the questions (correct answers are never sent to the browser)
    request.session[SESSION_START_KEY] = time.time()
    display_questions = [
        {"id": q["id"], "text": q["text"], "options": list(enumerate(q["options"]))}
        for q in questions
    ]
    return render(
        request,
        "iqtest/take_test.html",
        {
            "questions": display_questions,
            "age_group_label": AGE_GROUP_LABELS[group],
            "time_limit_seconds": settings.IQ_TEST_TIME_LIMIT_MINUTES * 60,
        },
    )


@login_required
def result(request, pk):
    # user=request.user ensures nobody can view someone else's result (404 instead).
    attempt = get_object_or_404(TestAttempt, pk=pk, user=request.user)
    return render(
        request,
        "iqtest/result.html",
        {"attempt": attempt, "age_group_label": AGE_GROUP_LABELS[attempt.age_group]},
    )


@login_required
def delete_attempt(request, pk):
    attempt = get_object_or_404(TestAttempt, pk=pk, user=request.user)
    if request.method == "POST":
        attempt.delete()
        messages.success(request, "Test attempt deleted.")
    return redirect("dashboard")
