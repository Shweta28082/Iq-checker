from django.conf import settings
from django.db import models

from .scoring import ALL_GROUP_LABELS, iq_category


class TestAttempt(models.Model):
    AGE_GROUP_CHOICES = list(ALL_GROUP_LABELS.items())

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="attempts"
    )
    age_at_test = models.PositiveSmallIntegerField()
    age_group = models.CharField(max_length=10, choices=AGE_GROUP_CHOICES)
    score = models.PositiveSmallIntegerField(help_text="Number of correct answers")
    total_questions = models.PositiveSmallIntegerField()
    iq_score = models.PositiveSmallIntegerField()
    category = models.CharField(max_length=40)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    answers = models.JSONField(default=list, help_text="Per-question review snapshot")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} – IQ {self.iq_score} ({self.created_at:%d %b %Y})"

    @property
    def age_group_label(self):
        return ALL_GROUP_LABELS.get(self.age_group, self.age_group)

    @property
    def percentage(self):
        return round(100 * self.score / self.total_questions) if self.total_questions else 0

    @property
    def category_description(self):
        return iq_category(self.iq_score)[1]

    @property
    def time_taken_display(self):
        minutes, seconds = divmod(self.time_taken_seconds, 60)
        return f"{minutes}m {seconds:02d}s"
