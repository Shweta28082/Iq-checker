import re

from django import forms


class PayForm(forms.Form):
    """What we ask before payment: where to email the result, and a phone number."""

    email = forms.EmailField(
        max_length=254,
        label="Email",
        widget=forms.EmailInput(attrs={"class": "input", "autocomplete": "email", "placeholder": "you@example.com"}),
        help_text="Your test link and your result are sent here.",
    )
    phone = forms.CharField(
        max_length=20,
        label="Phone number",
        widget=forms.TextInput(
            attrs={"class": "input", "type": "tel", "autocomplete": "tel", "placeholder": "+91 98765 43210"}
        ),
    )

    def clean_phone(self):
        raw = self.cleaned_data["phone"].strip()
        digits = re.sub(r"\D", "", raw)
        if not re.fullmatch(r"\+?[\d\s\-().]+", raw) or not 8 <= len(digits) <= 15:
            raise forms.ValidationError("Enter a valid phone number, for example +91 98765 43210.")
        return ("+" if raw.startswith("+") else "") + digits
