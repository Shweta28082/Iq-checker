import json
import logging

from django.conf import settings
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from payments import geo, orders
from payments.models import TestOrder

from . import emailer
from .questions import QUESTIONS_BY_ID, QUESTIONS_PER_TEST, select_questions
from .scoring import BAND_DIFFICULTY, REPRESENTATIVE_AGE, band_for, calculate_iq, iq_category

logger = logging.getLogger(__name__)

TEST_GROUP = "20+"  # one level for everyone: the hardest, adult set
DIFFICULTY = BAND_DIFFICULTY[TEST_GROUP]


def home(request):
    price = orders.price_for(geo.region(request))
    return render(request, "iqtest/home.html", {"price": price})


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


def _paid_order(token):
    """The order for this link, or a redirect to the payment status page when it isn't paid yet."""
    order = get_object_or_404(TestOrder, token=token)
    if order.status != TestOrder.PAID:
        return order, redirect("order_status", token=order.token)
    return order, None


def _seen_question_ids(order):
    """Questions this email address has already been given, most recent first, so they don't repeat."""
    seen = []
    previous = TestOrder.objects.filter(email__iexact=order.email).exclude(pk=order.pk)
    for other in previous.order_by("-created_at"):
        seen += other.question_ids
    return seen


def start_test(request, token):
    """The rules and a Start button. This is the link that is emailed after payment."""
    order, early = _paid_order(token)
    if early:
        return early
    if order.submitted_at:
        return redirect("result", token=order.token)
    if order.started_at:  # already begun (browser closed, link opened again): carry on
        return redirect("take_test", token=order.token)

    if request.method == "POST":
        if not order.question_ids:
            age = REPRESENTATIVE_AGE[TEST_GROUP]
            questions = select_questions(band_for(age)[4], seen_ids=_seen_question_ids(order))
            order.question_ids = [q["id"] for q in questions]
            order.save(update_fields=["question_ids"])
        return redirect("take_test", token=order.token)

    return render(
        request,
        "iqtest/test_intro.html",
        {"order": order, "question_count": QUESTIONS_PER_TEST, "time_limit": settings.IQ_TEST_TIME_LIMIT_MINUTES},
    )


def take_test(request, token):
    order, early = _paid_order(token)
    if early:
        return early
    if order.submitted_at:
        return redirect("result", token=order.token)
    questions = [QUESTIONS_BY_ID[qid] for qid in order.question_ids if qid in QUESTIONS_BY_ID]
    if not questions:
        return redirect("start_test", token=order.token)

    saved = order.saved_answers or {}

    if request.method == "POST":
        return _finish(order, questions, saved, request.POST)

    # GET: start the timer (only the first time, so refreshing doesn't reset it)
    if not order.started_at:
        order.started_at = timezone.now()
        order.save(update_fields=["started_at"])
    elapsed = int((timezone.now() - order.started_at).total_seconds())
    remaining = max(0, settings.IQ_TEST_TIME_LIMIT_MINUTES * 60 - elapsed)

    # Correct answers are never sent to the browser
    display_questions = [
        {
            "id": q["id"],
            "text": q["text"],
            "options": [(i, text, saved.get(q["id"]) == i) for i, text in enumerate(q["options"])],
        }
        for q in questions
    ]
    return render(
        request,
        "iqtest/take_test.html",
        {
            "order": order,
            "questions": display_questions,
            "difficulty": DIFFICULTY,
            "time_limit_seconds": remaining,
            "answered_count": sum(1 for q in questions if q["id"] in saved),
        },
    )


def _finish(order, questions, saved, posted):
    """Score the answers (what was posted, else what was saved as the user clicked), keep and email the result."""
    correct = 0
    review = []
    for q in questions:
        raw = posted.get(f"q_{q['id']}")
        if raw in (None, ""):
            # Nothing came with the form (for example the page was reloaded after time ran out)
            raw = saved.get(q["id"])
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

    now = timezone.now()
    time_taken = int((now - order.started_at).total_seconds()) if order.started_at else 0
    iq = calculate_iq(correct, len(questions), REPRESENTATIVE_AGE[TEST_GROUP])
    order.submitted_at = now
    order.score = correct
    order.total_questions = len(questions)
    order.iq_score = iq
    order.category = iq_category(iq)[0]
    order.time_taken_seconds = time_taken
    order.review = review
    order.save()

    try:
        subject, text, html = emailer.build_result_email(order, orders.result_url(order))
        emailer.send_message(order.email, subject, text, html)
        order.result_emailed = True
        order.save(update_fields=["result_emailed"])
    except Exception:  # the result page still works; never lose a result over an email problem
        logger.exception("Could not email the result for order %s", order.pk)
    return redirect("result", token=order.token)


@require_POST
def save_answers(request, token):
    """Called by the test page whenever an answer changes, so progress is never lost."""
    order = get_object_or_404(TestOrder, token=token, status=TestOrder.PAID)
    if order.submitted_at or not order.question_ids:
        return HttpResponse(status=204)
    try:
        incoming = json.loads(request.POST.get("answers", "{}"))
        assert isinstance(incoming, dict)
    except (ValueError, AssertionError):
        return HttpResponseBadRequest("bad answers")
    clean = {}
    for qid, idx in incoming.items():
        q = QUESTIONS_BY_ID.get(qid)
        if q is None or qid not in order.question_ids:
            continue
        if isinstance(idx, int) and not isinstance(idx, bool) and 0 <= idx < len(q["options"]):
            clean[qid] = idx
    order.saved_answers = clean  # the page always sends ALL its answers, so the latest call is complete
    order.save(update_fields=["saved_answers"])
    return HttpResponse(status=204)


def result(request, token):
    order = get_object_or_404(TestOrder, token=token, status=TestOrder.PAID)
    if not order.submitted_at:
        return redirect("start_test", token=order.token)
    return render(request, "iqtest/result.html", {"attempt": order, "difficulty": DIFFICULTY})
