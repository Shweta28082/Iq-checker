import uuid

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("payments", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="TestOrder",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("token", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("email", models.EmailField(max_length=254)),
                ("phone", models.CharField(max_length=20)),
                ("provider", models.CharField(choices=[("razorpay", "Razorpay"), ("paypal", "PayPal")], max_length=10)),
                ("currency", models.CharField(max_length=3)),
                ("amount_minor", models.PositiveIntegerField(help_text="Paise for INR, cents for USD")),
                ("provider_order_id", models.CharField(blank=True, max_length=64, null=True, unique=True)),
                ("provider_payment_id", models.CharField(blank=True, max_length=64)),
                ("status", models.CharField(choices=[("created", "Created"), ("paid", "Paid")], default="created", max_length=10)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("paid_at", models.DateTimeField(blank=True, null=True)),
                ("question_ids", models.JSONField(blank=True, default=list)),
                ("saved_answers", models.JSONField(blank=True, default=dict)),
                ("started_at", models.DateTimeField(blank=True, null=True)),
                ("submitted_at", models.DateTimeField(blank=True, null=True)),
                ("score", models.PositiveSmallIntegerField(blank=True, help_text="Number of correct answers", null=True)),
                ("total_questions", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("iq_score", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("category", models.CharField(blank=True, max_length=40)),
                ("time_taken_seconds", models.PositiveIntegerField(default=0)),
                ("review", models.JSONField(blank=True, default=list, help_text="Per-question review snapshot")),
                ("result_emailed", models.BooleanField(default=False)),
            ],
            options={
                "ordering": ["-created_at"],
            },
        ),
    ]
