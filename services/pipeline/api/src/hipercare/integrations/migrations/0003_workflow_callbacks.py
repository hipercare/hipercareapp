import uuid

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("integrations", "0002_workflowjob_input_snapshot_hash_and_more"),
        ("organizations", "0002_facility_department_carelocation_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="workflowjob",
            name="requested_action",
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.AddField(
            model_name="workflowjob",
            name="workflow_version",
            field=models.CharField(blank=True, max_length=80),
        ),
        migrations.CreateModel(
            name="WorkflowCallbackReceipt",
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
                ("external_event_id", models.UUIDField(unique=True)),
                ("idempotency_key", models.CharField(max_length=200)),
                ("workflow_version", models.CharField(max_length=80)),
                (
                    "outcome",
                    models.CharField(
                        choices=[
                            ("started", "Started"),
                            ("succeeded", "Succeeded"),
                            ("failed", "Failed"),
                        ],
                        max_length=16,
                    ),
                ),
                ("error_code", models.CharField(blank=True, max_length=80)),
                ("retryable", models.BooleanField(default=False)),
                (
                    "job",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="callback_receipts",
                        to="integrations.workflowjob",
                    ),
                ),
                (
                    "organization",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="workflow_callback_receipts",
                        to="organizations.organization",
                    ),
                ),
            ],
        ),
        migrations.AddConstraint(
            model_name="workflowcallbackreceipt",
            constraint=models.UniqueConstraint(
                fields=("job", "idempotency_key"),
                name="workflow_callback_idempotency_uniq",
            ),
        ),
    ]
