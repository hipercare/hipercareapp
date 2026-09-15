import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies: list[tuple[str, str]] = []
    operations = [
        migrations.CreateModel(
            name="AuditEvent",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4, editable=False, primary_key=True, serialize=False
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("actor_id", models.CharField(blank=True, default="", max_length=128)),
                ("organization_id", models.UUIDField(blank=True, null=True)),
                ("action", models.CharField(max_length=120)),
                ("resource_type", models.CharField(max_length=100)),
                ("resource_id", models.UUIDField(blank=True, null=True)),
                ("purpose", models.CharField(blank=True, max_length=80)),
                ("outcome", models.CharField(max_length=32)),
                ("correlation_id", models.UUIDField()),
                ("metadata", models.JSONField(blank=True, default=dict)),
            ],
            options={
                "indexes": [
                    models.Index(
                        fields=["organization_id", "created_at"],
                        name="audit_audit_organiz_4fc53a_idx",
                    ),
                    models.Index(
                        fields=["resource_type", "resource_id"],
                        name="audit_audit_resourc_2ab5ff_idx",
                    ),
                ]
            },
        )
    ]
