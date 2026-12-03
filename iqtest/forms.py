from django import forms

from .scoring import AGE_BANDS, BAND_DIFFICULTY


class AgeGroupForm(forms.Form):
    group = forms.ChoiceField(
        label="Your age group",
        choices=[("", "Select your age group")] + [(key, label) for key, label, *_ in AGE_BANDS],
        widget=forms.Select(attrs={"class": "input", "autofocus": True}),
        error_messages={"required": "Please select your age group.", "invalid_choice": "Please select your age group."},
    )
