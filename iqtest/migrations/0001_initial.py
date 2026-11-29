import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="TestAttempt",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("age_at_test", models.PositiveSmallIntegerField()),
                (
                    "age_group",
                    models.CharField(
                        choices=[
                            ("child", "Child (6–12 years)"),
                            ("teen", "Teen (13–17 years)"),
                            ("adult", "Adult (18+ years)"),
                        ],
                        max_length=10,
                    ),
                ),
                ("score", models.PositiveSmallIntegerField(help_text="Number of correct answers")),
                ("total_questions", models.PositiveSmallIntegerField()),
                ("iq_score", models.PositiveSmallIntegerField()),
                ("category", models.CharField(max_length=40)),
                ("time_taken_seconds", models.PositiveIntegerField(default=0)),
                ("answers", models.JSONField(default=list, help_text="Per-question review snapshot")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="attempts",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
    ]
