from django.core.exceptions import ValidationError
from django.db import models

from hipercare.common.models import UUIDTimeStampedModel


class ImmutableAuditQuerySet(models.QuerySet):
    def delete(self) -> tuple[int, dict[str, int]]:
        raise TypeError("Audit events are append-only")

    def update(self, **kwargs: object) -> int:
        raise TypeError("Audit events are append-only")


class AuditEvent(UUIDTimeStampedModel):
    SAFE_METADATA_KEYS = frozenset(
        {"break_glass", "job_id", "policy_version", "reason_code", "source"}
    )
    actor_id = models.CharField(max_length=128, blank=True, default="")
    organization_id = models.UUIDField(null=True, blank=True)
    action = models.CharField(max_length=120)
    resource_type = models.CharField(max_length=100)
    resource_id = models.UUIDField(null=True, blank=True)
    purpose = models.CharField(max_length=80, blank=True)
    outcome = models.CharField(max_length=32)
    correlation_id = models.UUIDField()
    metadata = models.JSONField(default=dict, blank=True)

    objects = models.Manager.from_queryset(ImmutableAuditQuerySet)()

    class Meta:
        indexes = [
            models.Index(fields=["organization_id", "created_at"]),
            models.Index(fields=["resource_type", "resource_id"]),
        ]

    def save(self, *args: object, **kwargs: object) -> None:
        if not self._state.adding:
            raise TypeError("Audit events are append-only")
        self.full_clean()
        super().save(*args, **kwargs)

    def clean(self) -> None:
        if not isinstance(self.metadata, dict):
            raise ValidationError({"metadata": "Audit metadata must be an object"})
        unknown_keys = set(self.metadata) - self.SAFE_METADATA_KEYS
        if unknown_keys:
            raise ValidationError(
                {"metadata": f"Unsupported audit metadata keys: {sorted(unknown_keys)}"}
            )
        for value in self.metadata.values():
            if not isinstance(value, (bool, int, str)) or (
                isinstance(value, str) and len(value) > 160
            ):
                raise ValidationError(
                    {"metadata": "Audit metadata values must be short scalar codes or identifiers"}
                )

    def delete(self, *args: object, **kwargs: object) -> tuple[int, dict[str, int]]:
        raise TypeError("Audit events are append-only")
