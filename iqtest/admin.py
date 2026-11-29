from django.contrib import admin

from .models import TestAttempt


@admin.register(TestAttempt)
class TestAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "iq_score", "category", "score", "total_questions",
                    "age_at_test", "age_group", "created_at")
    list_filter = ("age_group", "category", "created_at")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("answers",)
