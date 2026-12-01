from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0002_profile_phone_phoneotp"),
    ]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="email_verified",
            field=models.BooleanField(default=False),
        ),
        migrations.RenameField(
            model_name="phoneotp",
            old_name="phone",
            new_name="target",
        ),
        migrations.AlterField(
            model_name="phoneotp",
            name="target",
            field=models.CharField(db_index=True, max_length=254),
        ),
        migrations.AddField(
            model_name="phoneotp",
            name="channel",
            field=models.CharField(
                choices=[("whatsapp", "WhatsApp"), ("email", "Email")],
                default="whatsapp",
                max_length=10,
            ),
        ),
        migrations.AlterField(
            model_name="phoneotp",
            name="purpose",
            field=models.CharField(
                choices=[("signup", "Sign up"), ("login", "Log in"), ("link", "Add to account")],
                max_length=10,
            ),
        ),
        migrations.AlterModelOptions(
            name="phoneotp",
            options={"ordering": ["-created_at"], "verbose_name": "OTP code"},
        ),
    ]
