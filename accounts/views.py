"""
Passwordless authentication with one-time codes sent by WhatsApp OR email.

Sign up : name + (WhatsApp number or email) + date of birth → code → verify → account created
Log in  : WhatsApp number or email                         → code → verify → logged in
Profile : add / change WhatsApp number or email             → code → verify → saved
"""
import secrets
from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import otp as otp_service
from .forms import AddEmailForm, AddPhoneForm, LoginForm, OTPForm, ProfileForm, SignUpForm
from .models import Profile, get_profile
from .phone import mask_target

User = get_user_model()
FLOW_KEY = "otp_flow"      # session key holding the in-progress signup/login/link
NEXT_KEY = "login_next"    # where to go after login


def _channel_words(channel):
    return "by email" if channel == "email" else "on WhatsApp"


def _start_flow(request, target, channel, purpose, signup=None):
    """Send a code and remember what we're verifying. Raises OTPError."""
    code = otp_service.request_otp(target, channel, purpose)
    request.session[FLOW_KEY] = {
        "target": target,
        "channel": channel,
        "purpose": purpose,
        "signup": signup,
    }
    _code_sent(request, target, channel, code)


def _code_sent(request, target, channel, code):
    messages.success(request, f"We sent a 6-digit code {_channel_words(channel)} to {mask_target(target)}.")
    if settings.OTP_DEMO_MODE:
        messages.warning(request, f"Demo mode is on — your code is {code}. Turn OTP_DEMO_MODE off for real use.")


def _get_flow(request):
    flow = request.session.get(FLOW_KEY)
    if not flow or "target" not in flow:  # also clears flows saved by older versions
        request.session.pop(FLOW_KEY, None)
        return None
    return flow


def _unique_username():
    while True:
        name = f"user_{secrets.token_hex(5)}"
        if not User.objects.filter(username=name).exists():
            return name


# ---------------------------------------------------------------- sign up / log in

def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = SignUpForm(request.POST or None, initial={"method": request.GET.get("method", "whatsapp")})
    if request.method == "POST" and form.is_valid():
        channel, target = form.target()
        signup_data = {
            "first_name": form.cleaned_data["first_name"],
            "date_of_birth": form.cleaned_data["date_of_birth"].isoformat(),
        }
        try:
            _start_flow(request, target, channel, "signup", signup=signup_data)
        except otp_service.OTPError as exc:
            form.add_error(None, str(exc))
        else:
            return redirect("verify_otp")
    return render(request, "accounts/signup.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    next_url = request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        request.session[NEXT_KEY] = next_url

    form = LoginForm(request.POST or None, initial={"method": request.GET.get("method", "whatsapp")})
    if request.method == "POST" and form.is_valid():
        channel, target = form.target()
        try:
            _start_flow(request, target, channel, "login")
        except otp_service.OTPError as exc:
            form.add_error(None, str(exc))
        else:
            return redirect("verify_otp")
    return render(request, "registration/login.html", {"form": form, "show_next_notice": bool(next_url)})


# ---------------------------------------------------------------- add phone / email

@login_required
@require_POST
def add_contact(request, kind):
    """Start verifying a new WhatsApp number (kind='phone') or email (kind='email')."""
    if kind not in ("phone", "email"):
        raise Http404
    form_class = AddPhoneForm if kind == "phone" else AddEmailForm
    form = form_class(request.POST, user=request.user)
    if form.is_valid():
        target = form.cleaned_data[kind]
        channel = "whatsapp" if kind == "phone" else "email"
        try:
            _start_flow(request, target, channel, "link")
        except otp_service.OTPError as exc:
            messages.error(request, str(exc))
        else:
            return redirect("verify_otp")
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
    return redirect("profile")


# ---------------------------------------------------------------- verify code

def verify_otp(request):
    flow = _get_flow(request)
    if not flow:
        messages.info(request, "Enter your WhatsApp number or email to get a code.")
        return redirect("login")
    if flow["purpose"] == "link" and not request.user.is_authenticated:
        request.session.pop(FLOW_KEY, None)
        return redirect("login")

    form = OTPForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            otp_service.verify_otp(flow["target"], flow["purpose"], form.cleaned_data["code"])
        except otp_service.OTPError as exc:
            form.add_error("code", str(exc))
        else:
            return _finish(request, flow)

    back_url = {"signup": "signup", "login": "login", "link": "profile"}[flow["purpose"]]
    return render(
        request,
        "accounts/verify_otp.html",
        {
            "form": form,
            "masked_target": mask_target(flow["target"]),
            "channel": flow["channel"],
            "channel_words": _channel_words(flow["channel"]),
            "purpose": flow["purpose"],
            "back_url": back_url,
            "resend_wait": otp_service.seconds_until_resend(flow["target"]),
            "expiry_minutes": settings.OTP_EXPIRY_SECONDS // 60,
        },
    )


@require_POST
def resend_otp(request):
    flow = _get_flow(request)
    if not flow:
        return redirect("login")
    try:
        code = otp_service.request_otp(flow["target"], flow["channel"], flow["purpose"])
    except otp_service.OTPError as exc:
        messages.error(request, str(exc))
    else:
        _code_sent(request, flow["target"], flow["channel"], code)
    return redirect("verify_otp")


def _finish(request, flow):
    target, channel, purpose = flow["target"], flow["channel"], flow["purpose"]
    request.session.pop(FLOW_KEY, None)

    if purpose == "link":
        return _finish_link(request, target, channel)

    if purpose == "signup":
        data = flow["signup"]
        try:
            with transaction.atomic():
                if channel == "email":
                    if User.objects.filter(email__iexact=target).exists():
                        raise IntegrityError("email taken")
                    user = User(username=_unique_username(), first_name=data["first_name"], email=target)
                else:
                    user = User(username=target.lstrip("+"), first_name=data["first_name"])
                user.set_unusable_password()  # passwordless account
                user.save()
                Profile.objects.create(
                    user=user,
                    phone=target if channel == "whatsapp" else None,
                    email_verified=channel == "email",
                    date_of_birth=date.fromisoformat(data["date_of_birth"]),
                )
        except IntegrityError:
            messages.error(request, "This account already exists. Please log in.")
            return redirect("login")
        welcome = f"Welcome, {user.first_name}! Your account is ready."
    else:
        if channel == "email":
            user = User.objects.filter(
                email__iexact=target, is_active=True, profile__email_verified=True
            ).first()
        else:
            profile = Profile.objects.select_related("user").filter(phone=target, user__is_active=True).first()
            user = profile.user if profile else None
        if user is None:
            messages.error(request, "No active account found. Please sign up.")
            return redirect("signup")
        welcome = f"Welcome back, {user.first_name or 'there'}!"

    next_url = request.session.pop(NEXT_KEY, None)
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    messages.success(request, welcome)
    return redirect(next_url or "dashboard")


def _finish_link(request, target, channel):
    user = request.user
    prof = get_profile(user)
    if prof is None:
        messages.error(request, "Please add your date of birth first.")
        return redirect("profile")
    try:
        with transaction.atomic():
            if channel == "email":
                if User.objects.filter(email__iexact=target).exclude(pk=user.pk).exists():
                    raise IntegrityError("email taken")
                user.email = target
                user.save(update_fields=["email"])
                prof.email_verified = True
                prof.save(update_fields=["email_verified"])
            else:
                prof.phone = target
                prof.save(update_fields=["phone"])
    except IntegrityError:
        messages.error(request, "Another account already uses this. Nothing was changed.")
        return redirect("profile")
    what = "email" if channel == "email" else "WhatsApp number"
    messages.success(request, f"Your {what} is verified. You can now log in with it.")
    return redirect("profile")


# ---------------------------------------------------------------- profile

@login_required
def profile(request):
    user = request.user
    prof = get_profile(user)

    if request.method == "POST":
        form = ProfileForm(request.POST)
        if form.is_valid():
            user.first_name = form.cleaned_data["first_name"]
            user.save(update_fields=["first_name"])
            if prof is None:
                Profile.objects.create(user=user, date_of_birth=form.cleaned_data["date_of_birth"])
            else:
                prof.date_of_birth = form.cleaned_data["date_of_birth"]
                prof.save(update_fields=["date_of_birth"])
            messages.success(request, "Profile updated.")
            return redirect("dashboard")
    else:
        form = ProfileForm(
            initial={
                "first_name": user.first_name,
                "date_of_birth": prof.date_of_birth if prof else None,
            }
        )
    return render(
        request,
        "accounts/profile.html",
        {
            "form": form,
            "profile": prof,
            "phone_form": AddPhoneForm(user=user),
            "email_form": AddEmailForm(user=user),
            "email_verified": bool(prof and prof.email_verified and user.email),
        },
    )
