"""
WhatsApp OTP authentication — no passwords.

Sign up : name + WhatsApp number + date of birth  →  OTP on WhatsApp  →  verify  →  account created
Log in  : WhatsApp number                          →  OTP on WhatsApp  →  verify  →  logged in
"""
from datetime import date

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import otp as otp_service
from .forms import LoginForm, OTPForm, ProfileForm, SignUpForm
from .models import Profile, get_profile
from .phone import mask_phone

User = get_user_model()
FLOW_KEY = "otp_flow"      # session key holding the in-progress signup/login
NEXT_KEY = "login_next"    # where to go after login


def _code_sent(request, phone, code):
    messages.success(request, f"We sent a 6-digit code to your WhatsApp ({mask_phone(phone)}).")
    if settings.OTP_DEMO_MODE:
        messages.warning(request, f"Demo mode is on — your code is {code}. Turn OTP_DEMO_MODE off for real use.")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phone = form.cleaned_data["phone"]
        try:
            code = otp_service.request_otp(phone, "signup")
        except otp_service.OTPError as exc:
            form.add_error(None, str(exc))
        else:
            request.session[FLOW_KEY] = {
                "phone": phone,
                "purpose": "signup",
                "signup": {
                    "first_name": form.cleaned_data["first_name"],
                    "email": form.cleaned_data["email"],
                    "date_of_birth": form.cleaned_data["date_of_birth"].isoformat(),
                },
            }
            _code_sent(request, phone, code)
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

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        phone = form.cleaned_data["phone"]
        try:
            code = otp_service.request_otp(phone, "login")
        except otp_service.OTPError as exc:
            form.add_error(None, str(exc))
        else:
            request.session[FLOW_KEY] = {"phone": phone, "purpose": "login", "signup": None}
            _code_sent(request, phone, code)
            return redirect("verify_otp")
    return render(request, "registration/login.html", {"form": form, "show_next_notice": bool(next_url)})


def verify_otp(request):
    flow = request.session.get(FLOW_KEY)
    if not flow:
        messages.info(request, "Enter your WhatsApp number to get a login code.")
        return redirect("login")

    form = OTPForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            otp_service.verify_otp(flow["phone"], flow["purpose"], form.cleaned_data["code"])
        except otp_service.OTPError as exc:
            form.add_error("code", str(exc))
        else:
            return _finish_authentication(request, flow)

    return render(
        request,
        "accounts/verify_otp.html",
        {
            "form": form,
            "masked_phone": mask_phone(flow["phone"]),
            "purpose": flow["purpose"],
            "resend_wait": otp_service.seconds_until_resend(flow["phone"]),
            "expiry_minutes": settings.OTP_EXPIRY_SECONDS // 60,
        },
    )


@require_POST
def resend_otp(request):
    flow = request.session.get(FLOW_KEY)
    if not flow:
        return redirect("login")
    try:
        code = otp_service.request_otp(flow["phone"], flow["purpose"])
    except otp_service.OTPError as exc:
        messages.error(request, str(exc))
    else:
        _code_sent(request, flow["phone"], code)
    return redirect("verify_otp")


def _finish_authentication(request, flow):
    phone = flow["phone"]

    if flow["purpose"] == "signup":
        data = flow["signup"]
        try:
            with transaction.atomic():
                user = User(
                    username=phone.lstrip("+"),
                    first_name=data["first_name"],
                    email=data["email"],
                )
                user.set_unusable_password()  # OTP-only account: no password exists
                user.save()
                Profile.objects.create(
                    user=user, phone=phone, date_of_birth=date.fromisoformat(data["date_of_birth"])
                )
        except IntegrityError:
            request.session.pop(FLOW_KEY, None)
            messages.error(request, "This number is already registered. Please log in.")
            return redirect("login")
        welcome = f"Welcome, {user.first_name}! Your account is ready."
    else:
        profile = Profile.objects.select_related("user").filter(phone=phone).first()
        if profile is None or not profile.user.is_active:
            request.session.pop(FLOW_KEY, None)
            messages.error(request, "No active account uses this number. Please sign up.")
            return redirect("signup")
        user = profile.user
        welcome = f"Welcome back, {user.first_name or 'there'}!"

    request.session.pop(FLOW_KEY, None)
    next_url = request.session.pop(NEXT_KEY, None)
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    messages.success(request, welcome)
    return redirect(next_url or "dashboard")


@login_required
def profile(request):
    user = request.user
    prof = get_profile(user)

    if request.method == "POST":
        form = ProfileForm(request.POST, user=user)
        if form.is_valid():
            user.first_name = form.cleaned_data["first_name"]
            user.email = form.cleaned_data["email"]
            user.save()
            if prof is None:
                Profile.objects.create(user=user, date_of_birth=form.cleaned_data["date_of_birth"])
            else:
                prof.date_of_birth = form.cleaned_data["date_of_birth"]
                prof.save()
            messages.success(request, "Profile updated.")
            return redirect("dashboard")
    else:
        form = ProfileForm(
            user=user,
            initial={
                "first_name": user.first_name,
                "email": user.email,
                "date_of_birth": prof.date_of_birth if prof else None,
            },
        )
    return render(request, "accounts/profile.html", {"form": form, "profile": prof})
