import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("clinical_repositories", "0001_initial"),
        ("organizations", "0002_facility_department_carelocation_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="ExternalRepositoryConfiguration",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "repository_key",
                    models.SlugField(default="openemr-8-2", max_length=80),
                ),
                (
                    "adapter_version",
                    models.CharField(default="foundation-1", max_length=80),
                ),
                ("fhir_version", models.CharField(default="4.0.1", max_length=24)),
                ("base_url", models.URLField(max_length=500)),
                ("external_organization_identifier", models.CharField(max_length=64)),
                (
                    "service_identity_alias",
                    models.SlugField(
                        help_text=(
                            "Secret-manager identity alias only; never a token or credential value."
                        ),
                        max_length=80,
                    ),
                ),
                ("is_enabled", models.BooleanField(default=False)),
                (
                    "organization",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="external_repository_configuration",
                        to="organizations.organization",
                    ),
                ),
            ],
        ),
        migrations.AddConstraint(
            model_name="externalresourcelink",
            constraint=models.UniqueConstraint(
                condition=models.Q(("local_resource_id__isnull", False)),
                fields=(
                    "organization",
                    "repository_key",
                    "resource_type",
                    "local_resource_id",
                ),
                name="external_local_resource_link_uniq",
            ),
        ),
    ]
