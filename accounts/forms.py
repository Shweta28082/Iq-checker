from datetime import date

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model

from .models import Profile, calculate_age
from .phone import InvalidPhone, normalize_phone

User = get_user_model()
MIN_AGE = 6
MAX_AGE = 110


def validate_dob(dob):
    if dob > date.today():
        raise forms.ValidationError("Date of birth can't be in the future.")
    age = calculate_age(dob)
    if age < MIN_AGE:
        raise forms.ValidationError(f"You must be at least {MIN_AGE} years old to take the test.")
    if age > MAX_AGE:
        raise forms.ValidationError("Please enter a valid date of birth.")
    return dob


def validate_unique_email(email, exclude_user=None):
    email = (email or "").strip().lower()
    if not email:
        return ""
    qs = User.objects.filter(email__iexact=email)
    if exclude_user is not None:
        qs = qs.exclude(pk=exclude_user.pk)
    if qs.exists():
        raise forms.ValidationError("Another account already uses this email.")
    return email


class PhoneField(forms.CharField):
    """Accepts '98765 43210', '+91 98765-43210', etc. and returns '+919876543210'."""

    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", 20)
        kwargs.setdefault("label", "WhatsApp number")
        kwargs.setdefault("help_text", "Add your country code if you're outside India, e.g. +44 7911 123456.")
        super().__init__(**kwargs)
        self.widget.attrs.update(
            {"inputmode": "tel", "autocomplete": "tel", "placeholder": "+91 98765 43210"}
        )

    def clean(self, value):
        value = super().clean(value)
        try:
            return normalize_phone(value, settings.DEFAULT_COUNTRY_CODE)
        except InvalidPhone as exc:
            raise forms.ValidationError(str(exc))


class StyledFormMixin:
    """Adds a CSS class to every widget so the forms look consistent."""

    def _style_fields(self):
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "input")


class SignUpForm(StyledFormMixin, forms.Form):
    first_name = forms.CharField(max_length=50, label="Full name")
    phone = PhoneField()
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Used to compare your score with people of your age.",
    )
    email = forms.EmailField(required=False, label="Email (optional)")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if Profile.objects.filter(phone=phone).exists():
            raise forms.ValidationError("This number is already registered. Please log in instead.")
        return phone

    def clean_email(self):
        return validate_unique_email(self.cleaned_data.get("email"))

    def clean_date_of_birth(self):
        return validate_dob(self.cleaned_data["date_of_birth"])


class LoginForm(StyledFormMixin, forms.Form):
    phone = PhoneField(help_text="")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()
        self.fields["phone"].widget.attrs["autofocus"] = True

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if not Profile.objects.filter(phone=phone, user__is_active=True).exists():
            raise forms.ValidationError("No account uses this number yet. Please sign up first.")
        return phone


class OTPForm(StyledFormMixin, forms.Form):
    code = forms.CharField(
        label="6-digit code",
        min_length=6,
        max_length=6,
        widget=forms.TextInput(
            attrs={
                "inputmode": "numeric",
                "autocomplete": "one-time-code",
                "pattern": r"\d{6}",
                "placeholder": "••••••",
                "autofocus": True,
                "class": "input otp-input",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_code(self):
        code = self.cleaned_data["code"].strip()
        if not code.isdigit():
            raise forms.ValidationError("The code contains only numbers.")
        return code


class ProfileForm(StyledFormMixin, forms.Form):
    first_name = forms.CharField(max_length=50, label="Full name")
    email = forms.EmailField(required=False, label="Email (optional)")
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_email(self):
        return validate_unique_email(self.cleaned_data.get("email"), exclude_user=self.user)

    def clean_date_of_birth(self):
        return validate_dob(self.cleaned_data["date_of_birth"])
