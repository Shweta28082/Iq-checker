from datetime import date

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model

from .models import Profile, calculate_age
from .phone import InvalidPhone, normalize_phone

User = get_user_model()
MIN_AGE = 6
MAX_AGE = 110

METHOD_CHOICES = [("whatsapp", "WhatsApp"), ("email", "Email")]


def validate_dob(dob):
    if dob > date.today():
        raise forms.ValidationError("Date of birth can't be in the future.")
    age = calculate_age(dob)
    if age < MIN_AGE:
        raise forms.ValidationError(f"You must be at least {MIN_AGE} years old to take the test.")
    if age > MAX_AGE:
        raise forms.ValidationError("Please enter a valid date of birth.")
    return dob


def email_taken(email, exclude_user=None):
    qs = User.objects.filter(email__iexact=email)
    if exclude_user is not None:
        qs = qs.exclude(pk=exclude_user.pk)
    return qs.exists()


def phone_taken(phone, exclude_user=None):
    qs = Profile.objects.filter(phone=phone)
    if exclude_user is not None:
        qs = qs.exclude(user=exclude_user)
    return qs.exists()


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
        if not value:
            return ""
        try:
            return normalize_phone(value, settings.DEFAULT_COUNTRY_CODE)
        except InvalidPhone as exc:
            raise forms.ValidationError(str(exc))


class LowerEmailField(forms.EmailField):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.widget.attrs.update({"autocomplete": "email", "placeholder": "you@example.com"})

    def clean(self, value):
        return (super().clean(value) or "").strip().lower()


class StyledFormMixin:
    """Adds a CSS class to every widget so the forms look consistent."""

    def _style_fields(self):
        for name, field in self.fields.items():
            if name != "method":
                field.widget.attrs.setdefault("class", "input")


class MethodFormMixin:
    """A form where the user picks WhatsApp or email and fills in only that field."""

    def target(self):
        """(channel, target) after validation."""
        method = self.cleaned_data["method"]
        return method, self.cleaned_data["phone" if method == "whatsapp" else "email"]

    def _check_method_field(self, cleaned):
        method = cleaned.get("method") or "whatsapp"
        field = "phone" if method == "whatsapp" else "email"
        other = "email" if field == "phone" else "phone"
        # Ignore anything typed in the hidden (unselected) field
        self._errors.pop(other, None)
        cleaned[other] = ""
        if field not in self.errors and not cleaned.get(field):
            label = "your WhatsApp number" if field == "phone" else "your email address"
            self.add_error(field, f"Enter {label}.")
            return method, None
        return method, cleaned.get(field)


class SignUpForm(MethodFormMixin, StyledFormMixin, forms.Form):
    first_name = forms.CharField(max_length=50, label="Full name")
    method = forms.ChoiceField(choices=METHOD_CHOICES, initial="whatsapp", widget=forms.RadioSelect,
                               label="Get your code by")
    phone = PhoneField(required=False)
    email = LowerEmailField(required=False, label="Email address")
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Used to compare your score with people of your age.",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_date_of_birth(self):
        return validate_dob(self.cleaned_data["date_of_birth"])

    def clean(self):
        cleaned = super().clean()
        method, value = self._check_method_field(cleaned)
        if value and method == "whatsapp" and phone_taken(value):
            self.add_error("phone", "This number is already registered. Please log in instead.")
        if value and method == "email" and email_taken(value):
            self.add_error("email", "This email is already registered. Please log in instead.")
        return cleaned


class LoginForm(MethodFormMixin, StyledFormMixin, forms.Form):
    method = forms.ChoiceField(choices=METHOD_CHOICES, initial="whatsapp", widget=forms.RadioSelect,
                               label="Log in with")
    phone = PhoneField(required=False, help_text="")
    email = LowerEmailField(required=False, label="Email address")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean(self):
        cleaned = super().clean()
        method, value = self._check_method_field(cleaned)
        if not value:
            return cleaned
        if method == "whatsapp":
            if not Profile.objects.filter(phone=value, user__is_active=True).exists():
                self.add_error("phone", "No account uses this number yet. Please sign up first.")
        else:
            if not User.objects.filter(email__iexact=value, is_active=True,
                                       profile__email_verified=True).exists():
                self.add_error(
                    "email",
                    "No account can log in with this email yet. Sign up, or log in with "
                    "WhatsApp and add your email on your Profile page.",
                )
        return cleaned


class AddPhoneForm(StyledFormMixin, forms.Form):
    phone = PhoneField()

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if phone_taken(phone, exclude_user=self.user):
            raise forms.ValidationError("Another account already uses this number.")
        return phone


class AddEmailForm(StyledFormMixin, forms.Form):
    email = LowerEmailField(label="Email address")

    def __init__(self, *args, user=None, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_email(self):
        email = self.cleaned_data["email"]
        if email_taken(email, exclude_user=self.user):
            raise forms.ValidationError("Another account already uses this email.")
        return email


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
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_date_of_birth(self):
        return validate_dob(self.cleaned_data["date_of_birth"])
