import uuid

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("organizations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="AsyncJob",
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
                    "job_type",
                    models.CharField(
                        choices=[
                            (
                                "ai_draft_documentation_v1",
                                "AI draft documentation v1",
                            ),
                            (
                                "document_text_extraction_v1",
                                "Document text extraction v1",
                            ),
                        ],
                        max_length=80,
                    ),
                ),
                (
                    "state",
                    models.CharField(
                        choices=[
                            ("queued", "Queued"),
                            ("running", "Running"),
                            ("succeeded", "Succeeded"),
                            ("failed", "Failed"),
                            ("cancelled", "Cancelled"),
                            ("needs_review", "Needs review"),
                        ],
                        default="queued",
                        max_length=16,
                    ),
                ),
                ("progress", models.PositiveSmallIntegerField(default=0)),
                ("idempotency_key", models.CharField(max_length=200)),
                ("correlation_id", models.UUIDField(default=uuid.uuid4, editable=False)),
                (
                    "dispatch_id",
                    models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
                ),
                ("attempt_count", models.PositiveSmallIntegerField(default=0)),
                ("manual_retry_count", models.PositiveSmallIntegerField(default=0)),
                (
                    "error_classification",
                    models.CharField(
                        blank=True,
                        choices=[
                            ("", "None"),
                            ("transient", "Transient"),
                            ("permanent", "Permanent"),
                        ],
                        default="",
                        max_length=16,
                    ),
                ),
                ("error_code", models.CharField(blank=True, max_length=80)),
                ("input_reference", models.CharField(max_length=300)),
                ("output_reference", models.CharField(blank=True, max_length=300)),
                (
                    "review_state",
                    models.CharField(
                        choices=[
                            ("not_required", "Not required"),
                            ("pending", "Pending"),
                            ("accepted", "Accepted"),
                            ("rejected", "Rejected"),
                        ],
                        default="not_required",
                        max_length=16,
                    ),
                ),
                ("started_at", models.DateTimeField(blank=True, null=True)),
                ("finished_at", models.DateTimeField(blank=True, null=True)),
                ("cancellation_requested_at", models.DateTimeField(blank=True, null=True)),
                (
                    "organization",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="async_jobs",
                        to="organizations.organization",
                    ),
                ),
                (
                    "requested_by",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="requested_async_jobs",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "indexes": [
                    models.Index(
                        fields=["organization", "state", "created_at"],
                        name="jobs_asyncj_organiz_54747a_idx",
                    ),
                    models.Index(
                        fields=["state", "updated_at"],
                        name="jobs_asyncj_state_5e8e9d_idx",
                    ),
                ],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("organization", "job_type", "idempotency_key"),
                        name="async_job_idempotency_uniq",
                    ),
                    models.CheckConstraint(
                        condition=models.Q(("progress__lte", 100)),
                        name="async_job_progress_lte_100",
                    ),
                ],
            },
        )
    ]
