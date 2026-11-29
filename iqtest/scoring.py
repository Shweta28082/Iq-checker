"""
Age-adjusted IQ scoring.

How it works:
1. Each age group gets its own set of questions (see questions.py).
2. For each age we define an *expected* score (mean) and spread (standard deviation)
   as a fraction of questions answered correctly. Younger children are expected to
   score lower than older children, and so on.
3. Your raw score is compared with the expectation for YOUR age:
       z  = (your_fraction - expected_mean) / expected_sd
       IQ = 100 + 15 * z           (the standard IQ scale: mean 100, SD 15)

So the same raw score gives a HIGHER IQ to a younger person than to an older one.
NOTE: the norms below are illustrative, not from a standardised population sample.
"""

AGE_GROUP_LABELS = {
    "child": "Child (6–12 years)",
    "teen": "Teen (13–17 years)",
    "adult": "Adult (18+ years)",
}

IQ_MIN, IQ_MAX = 55, 160


def age_group_for(age):
    if age <= 12:
        return "child"
    if age <= 17:
        return "teen"
    return "adult"


def _interpolate(age, age_lo, age_hi, val_lo, val_hi):
    age = max(age_lo, min(age, age_hi))
    return val_lo + (val_hi - val_lo) * (age - age_lo) / (age_hi - age_lo)


def expected_performance(age):
    """Return (mean_fraction_correct, sd_fraction) expected for a given age."""
    if age <= 12:            # children improve quickly year by year
        return _interpolate(age, 6, 12, 0.40, 0.70), 0.18
    if age <= 17:            # teens
        return _interpolate(age, 13, 17, 0.55, 0.67), 0.18
    if age < 60:             # adults
        return 0.62, 0.19
    if age < 70:             # older adults: norms adjusted, as real IQ tests do
        return 0.58, 0.19
    return 0.54, 0.19


def calculate_iq(correct, total, age):
    if total == 0:
        return 100
    mean, sd = expected_performance(age)
    z = (correct / total - mean) / sd
    iq = round(100 + 15 * z)
    return max(IQ_MIN, min(IQ_MAX, iq))


IQ_BANDS = [
    (130, "Very Superior", "Exceptional reasoning — well above most people your age."),
    (120, "Superior", "Strong reasoning skills, clearly above average for your age."),
    (110, "High Average", "Above average problem-solving for your age group."),
    (90, "Average", "Right in the typical range for people your age — where most people score."),
    (80, "Low Average", "Slightly below the typical range. Practice puzzles can help!"),
    (70, "Borderline", "Below the typical range for your age on this test."),
    (0, "Needs Improvement", "This attempt was well below the typical range. Try again when rested."),
]


def iq_category(iq):
    """Return (label, description) for an IQ score."""
    for threshold, label, description in IQ_BANDS:
        if iq >= threshold:
            return label, description
    return IQ_BANDS[-1][1], IQ_BANDS[-1][2]
