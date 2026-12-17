"""
Emails the site sends: the test link after a payment, and the result after a test.

Pick the provider with the EMAIL_PROVIDER environment variable:

  console - (default) sends nothing; prints the email in the server log.
  brevo   - Brevo HTTP API (free: 300 emails/day). Works on Render's free plan.
  smtp    - Normal SMTP. NOTE: Render's FREE plan blocks SMTP ports.
"""
import json
import logging
import urllib.error
import urllib.request

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils.html import escape

from .questions import QUESTIONS_PER_TEST

logger = logging.getLogger(__name__)
TIMEOUT_SECONDS = 10


class EmailSendError(Exception):
    pass


# ---------------------------------------------------------------- Sending

def send_message(to, subject, text, html):
    provider = settings.EMAIL_PROVIDER
    if provider == "brevo":
        _send_brevo(to, subject, text, html)
    elif provider == "smtp":
        _send_smtp(to, subject, text, html)
    elif provider == "console":
        logger.warning("[Email - console mode] to=%s subject=%s\n%s", to, subject, text)
    else:
        raise EmailSendError(f"Unknown EMAIL_PROVIDER '{provider}'. Use console, brevo or smtp.")


def _send_brevo(to, subject, text, html):
    missing = [n for n in ("BREVO_API_KEY", "EMAIL_FROM") if not getattr(settings, n, "")]
    if missing:
        raise EmailSendError("Missing settings: " + ", ".join(missing))
    payload = {
        "sender": {"name": settings.EMAIL_FROM_NAME, "email": settings.EMAIL_FROM},
        "to": [{"email": to}],
        "subject": subject,
        "htmlContent": html,
        "textContent": text,
    }
    request = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode(),
        headers={"api-key": settings.BREVO_API_KEY, "content-type": "application/json", "accept": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS):
            pass
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        logger.error("Brevo API error %s: %s", exc.code, detail)
        raise EmailSendError(f"Brevo API returned HTTP {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        logger.error("Brevo API unreachable: %s", exc)
        raise EmailSendError("Couldn't reach the Brevo API") from exc


def _send_smtp(to, subject, text, html):
    sender = f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>" if settings.EMAIL_FROM else None
    message = EmailMultiAlternatives(subject, text, sender, [to])
    message.attach_alternative(html, "text/html")
    try:
        message.send(fail_silently=False)
    except Exception as exc:  # smtplib / socket errors
        logger.error("SMTP send failed: %s", exc)
        raise EmailSendError(str(exc)) from exc


# ---------------------------------------------------------------- Writing

def _page(title, inner_html):
    return f"""<!doctype html>
<html><body style="margin:0;background:#f6f7fb;font-family:Arial,Helvetica,sans-serif;color:#1c1f2e">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="padding:28px 12px">
    <tr><td align="center">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
             style="max-width:560px;background:#ffffff;border:1px solid #e4e6ef;border-radius:14px;padding:26px">
        <tr><td style="font-size:18px;font-weight:bold;padding-bottom:6px">{escape(settings.BUSINESS_NAME)}</td></tr>
        <tr><td style="font-size:22px;font-weight:bold;padding-bottom:14px">{escape(title)}</td></tr>
        <tr><td style="font-size:15px;line-height:1.55">{inner_html}</td></tr>
      </table>
    </td></tr>
  </table>
</body></html>"""


def _button(url, label):
    return (
        f'<p style="margin:20px 0"><a href="{escape(url)}" style="background:#4f46e5;color:#ffffff;'
        f'text-decoration:none;padding:12px 20px;border-radius:8px;font-weight:bold;display:inline-block">'
        f"{escape(label)}</a></p>"
    )


def build_payment_email(order, test_url):
    """Sent as soon as the payment is confirmed. Returns (subject, text, html)."""
    minutes = settings.IQ_TEST_TIME_LIMIT_MINUTES
    subject = "Your IQ test is ready"
    text = (
        f"Thank you for your payment of {order.amount_display}.\n\n"
        f"Start your IQ test here:\n{test_url}\n\n"
        f"The test has {QUESTIONS_PER_TEST} questions and {minutes} minutes. The timer starts when you press Start. "
        "Keep this link: it is your ticket for one test, and you can come back to it if your browser closes.\n\n"
        "Your score and answers will be emailed to this address when you finish."
    )
    inner = (
        f"<p>Thank you for your payment of <strong>{escape(order.amount_display)}</strong>.</p>"
        f"<p>Your test has {QUESTIONS_PER_TEST} questions and {minutes} minutes. The timer starts when you press Start.</p>"
        + _button(test_url, "Start your test")
        + '<p style="color:#6b7084;font-size:13px">Keep this email: the link is your ticket for one test, '
        "and you can come back to it if your browser closes. Your score and answers will be emailed to "
        "this address when you finish.</p>"
    )
    return subject, text, _page("Your IQ test is ready", inner)


def build_result_email(order, result_url):
    """Sent when the test is submitted. Returns (subject, text, html)."""
    subject = f"Your IQ score: {order.iq_score} ({order.category})"
    lines = [
        f"Your IQ score: {order.iq_score}",
        f"Category: {order.category}",
        f"Correct answers: {order.score} of {order.total_questions} ({order.percentage}%)",
        f"Time taken: {order.time_taken_display}",
        "",
        order.category_description,
        "",
        "Your answers:",
    ]
    rows = []
    for number, item in enumerate(order.review, start=1):
        mine = item.get("your_answer") or "Not answered"
        verdict = "Correct" if item.get("is_correct") else "Wrong"
        lines.append(f"{number}. {item.get('question', '')}")
        lines.append(f"   Your answer: {mine} - {verdict}")
        if not item.get("is_correct"):
            lines.append(f"   Correct answer: {item.get('correct_answer', '')}")
        colour = "#1b7f4b" if item.get("is_correct") else "#c92a2a"
        wrong = (
            ""
            if item.get("is_correct")
            else f'<div style="color:#6b7084">Correct answer: {escape(item.get("correct_answer", ""))}</div>'
        )
        rows.append(
            f'<tr><td style="padding:10px 0;border-top:1px solid #e4e6ef">'
            f'<div style="font-weight:bold">{number}. {escape(item.get("question", ""))}</div>'
            f'<div>Your answer: {escape(mine)} <span style="color:{colour};font-weight:bold">{verdict}</span></div>'
            f"{wrong}</td></tr>"
        )
    lines += ["", f"You can also see this result online: {result_url}"]
    text = "\n".join(lines)
    inner = (
        f'<p style="font-size:42px;font-weight:bold;margin:4px 0;color:#4f46e5">{order.iq_score}</p>'
        f'<p style="margin:0 0 4px;font-weight:bold">{escape(order.category)}</p>'
        f'<p style="color:#6b7084;margin:0 0 14px">{escape(order.category_description)}</p>'
        f"<p>Correct answers: <strong>{order.score} of {order.total_questions}</strong> ({order.percentage}%)<br>"
        f"Time taken: <strong>{escape(order.time_taken_display)}</strong></p>"
        + _button(result_url, "See your result online")
        + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0">'
        + "".join(rows)
        + "</table>"
        + '<p style="color:#6b7084;font-size:13px;margin-top:18px">This is a fun puzzle test, '
        "not a clinical or standardised IQ test.</p>"
    )
    return subject, text, _page("Your IQ result", inner)
