from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("iqtest", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="testattempt",
            name="age_group",
            field=models.CharField(
                choices=[
                    ("6-8", "Ages 6–8"),
                    ("9-12", "Ages 9–12"),
                    ("13-15", "Ages 13–15"),
                    ("16-17", "Ages 16–17"),
                    ("18+", "Ages 18+"),
                    ("child", "Child (6–12 years)"),
                    ("teen", "Teen (13–17 years)"),
                    ("adult", "Adult (18+ years)"),
                ],
                max_length=10,
            ),
        ),
    ]
