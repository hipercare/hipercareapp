import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("organizations", "0002_facility_department_carelocation_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="DeploymentConfiguration",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "mode",
                    models.CharField(
                        choices=[
                            ("native", "HiPerCare Native"),
                            ("connected", "HiPerCare Connected"),
                        ],
                        max_length=16,
                    ),
                ),
                (
                    "profile",
                    models.CharField(
                        choices=[
                            ("solo", "Solo practice"),
                            ("clinic", "Clinic"),
                            ("hospital_connected", "Hospital connected"),
                            ("hospital_native", "Hospital native (future)"),
                        ],
                        max_length=32,
                    ),
                ),
                ("repository_key", models.SlugField(max_length=80)),
                ("enabled_capabilities", models.JSONField(blank=True, default=list)),
                ("config_version", models.PositiveIntegerField(default=1)),
                ("is_active", models.BooleanField(default=False)),
                (
                    "organization",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="deployment_configuration",
                        to="organizations.organization",
                    ),
                ),
            ],
            options={
                "abstract": False,
            },
        ),
    ]
