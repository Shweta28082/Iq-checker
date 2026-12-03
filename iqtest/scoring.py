"""
Age-adjusted IQ scoring.

How it works:
1. The user enters their age before starting. Their age falls into one of five
   AGE_BANDS, and each band has a target difficulty. The test picks the 12
   questions closest to that difficulty (see questions.py).
2. For each age we define an *expected* score (mean) and spread (standard
   deviation) as a fraction of questions answered correctly.
3. Your raw score is compared with the expectation for YOUR age:
       z  = (your_fraction - expected_mean) / expected_sd
       IQ = 100 + 15 * z           (the standard IQ scale: mean 100, SD 15)

So harder questions are given to older people, and within a band a younger
person needs fewer correct answers for the same IQ.
NOTE: the norms below are illustrative, not from a standardised population sample.
"""

MIN_AGE, MAX_AGE = 6, 100

# key, label, lowest age, highest age, target difficulty (1 = very easy … 5 = very hard)
AGE_BANDS = [
    ("8-11", "8–11 years", 8, 11, 2.0),
    ("12-15", "12–15 years", 12, 15, 3.0),
    ("16-19", "16–19 years", 16, 19, 3.9),
    ("20+", "Above 19 (20+ years)", 20, MAX_AGE, 5.6),
]
# The user picks a group, not an exact age, so each group is scored as this typical age
REPRESENTATIVE_AGE = {"8-11": 10, "12-15": 14, "16-19": 18, "20+": 30}
DIFFICULTY_NAMES = {1: "Very easy", 2: "Easy", 3: "Medium", 4: "Hard", 5: "Very hard"}
# How each band's question set is described to the user
BAND_DIFFICULTY = {"8-11": "Easy", "12-15": "Medium", "16-19": "Hard", "20+": "Very hard"}

AGE_GROUP_LABELS = {key: label for key, label, *_ in AGE_BANDS}
# Groups used by earlier versions of the app, kept so old results still display
LEGACY_GROUP_LABELS = {
    "6-8": "Ages 6–8", "9-12": "Ages 9–12", "13-15": "Ages 13–15", "16-17": "Ages 16–17", "18+": "Ages 18+",
    "child": "Child (6–12 years)",
    "teen": "Teen (13–17 years)",
    "adult": "Adult (18+ years)",
}
ALL_GROUP_LABELS = {**LEGACY_GROUP_LABELS, **AGE_GROUP_LABELS}

IQ_MIN, IQ_MAX = 55, 160


def band_for(age):
    """Return the band tuple (key, label, lo, hi, target_level) for an age."""
    for band in AGE_BANDS:
        if band[2] <= age <= band[3]:
            return band
    return AGE_BANDS[0] if age < MIN_AGE else AGE_BANDS[-1]


def age_group_for(age):
    return band_for(age)[0]


def target_level_for(age):
    return band_for(age)[4]


def difficulty_name(level):
    return DIFFICULTY_NAMES[max(1, min(5, round(level)))]


def _interpolate(age, age_lo, age_hi, val_lo, val_hi):
    if age_hi == age_lo:
        return val_lo
    age = max(age_lo, min(age, age_hi))
    return val_lo + (val_hi - val_lo) * (age - age_lo) / (age_hi - age_lo)


def expected_performance(age):
    """
    Return (mean_fraction_correct, sd_fraction) expected for a given age.

    Questions are matched to each band, so the expected score restarts at each band
    and rises with age inside it (an older child in the band is expected to do better).
    """
    key, _label, lo, hi, _target = band_for(age)
    if key == "20+":
        # The 20+ set is the hardest, so the expected share of correct answers is lower
        if age < 60:
            return 0.50, 0.19
        if age < 70:             # older adults: norms adjusted, as real IQ tests do
            return 0.46, 0.19
        return 0.42, 0.19
    return _interpolate(age, lo, hi, 0.50, 0.66), 0.18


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
