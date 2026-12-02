from django import forms

from .scoring import MAX_AGE, MIN_AGE


class AgeForm(forms.Form):
    age = forms.IntegerField(
        label="Your age",
        min_value=MIN_AGE,
        max_value=MAX_AGE,
        widget=forms.NumberInput(attrs={"class": "input age-input", "inputmode": "numeric", "autofocus": True}),
        error_messages={
            "min_value": f"The test is for ages {MIN_AGE} and up.",
            "max_value": "Please enter a valid age.",
        },
    )
