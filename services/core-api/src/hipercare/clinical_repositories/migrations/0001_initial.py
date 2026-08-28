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
            name="AdapterConformance",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("repository_key", models.SlugField(max_length=80)),
                ("adapter_version", models.CharField(max_length=80)),
                ("fhir_version", models.CharField(blank=True, max_length=24)),
                ("supported_operations", models.JSONField(default=list)),
                ("is_approved", models.BooleanField(default=False)),
                ("checked_at", models.DateTimeField()),
                (
                    "organization",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="repository_conformance_records",
                        to="organizations.organization",
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="ExternalResourceLink",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("repository_key", models.SlugField(max_length=80)),
                ("resource_type", models.CharField(max_length=80)),
                ("local_resource_id", models.UUIDField(blank=True, null=True)),
                ("external_identifier", models.CharField(max_length=240)),
                ("source_version", models.CharField(blank=True, max_length=160)),
                (
                    "reconciliation_state",
                    models.CharField(
                        choices=[
                            ("synchronized", "Synchronized"),
                            ("pending", "Pending"),
                            ("conflict", "Conflict"),
                            ("failed", "Failed"),
                        ],
                        default="synchronized",
                        max_length=16,
                    ),
                ),
                ("idempotency_key", models.CharField(blank=True, max_length=200)),
                (
                    "organization",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="external_resource_links",
                        to="organizations.organization",
                    ),
                ),
            ],
        ),
        migrations.AddConstraint(
            model_name="adapterconformance",
            constraint=models.UniqueConstraint(
                fields=("organization", "repository_key", "adapter_version"),
                name="repository_adapter_version_uniq",
            ),
        ),
        migrations.AddIndex(
            model_name="externalresourcelink",
            index=models.Index(
                fields=["organization", "resource_type", "local_resource_id"],
                name="clinical_re_organiz_62b01b_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="externalresourcelink",
            index=models.Index(
                fields=["reconciliation_state", "updated_at"], name="clinical_re_reconci_d2f85d_idx"
            ),
        ),
        migrations.AddConstraint(
            model_name="externalresourcelink",
            constraint=models.UniqueConstraint(
                fields=("organization", "repository_key", "resource_type", "external_identifier"),
                name="external_repository_resource_uniq",
            ),
        ),
    ]
