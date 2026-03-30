from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="JwtFootprint",
            fields=[
                ("id", models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, serialize=False)),
                ("event", models.CharField(choices=[("ISSUED", "ISSUED"), ("REFRESHED", "REFRESHED"), ("LOGOUT", "LOGOUT")], max_length=16)),
                ("token_type", models.CharField(choices=[("access", "access"), ("refresh", "refresh")], max_length=16)),
                ("jti", models.CharField(max_length=255, blank=True)),
                ("ip_address", models.GenericIPAddressField(null=True, blank=True)),
                ("user_agent", models.TextField(blank=True)),
                ("path", models.CharField(max_length=255, blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "organization",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="jwt_footprints",
                        to="accounts.organization",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="jwt_footprints",
                        to="accounts.user",
                    ),
                ),
            ],
            options={
                "indexes": [
                    models.Index(fields=["created_at"], name="accounts_jwt_created_0f8f6f_idx"),
                    models.Index(fields=["event"], name="accounts_jwt_event_836bb0_idx"),
                    models.Index(fields=["token_type"], name="accounts_jwt_token_t_825d94_idx"),
                    models.Index(fields=["jti"], name="accounts_jwt_jti_152b87_idx"),
                ]
            },
        ),
    ]
