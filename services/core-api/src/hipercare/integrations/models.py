import re

from django.core.exceptions import ValidationError
from django.db import models

from hipercare.common.models import UUIDTimeStampedModel
from hipercare.organizations.models import Organization


class WorkflowJob(UUIDTimeStampedModel):
    class State(models.TextChoices):
        PENDING = "pending", "Pending"
        RUNNING = "running", "Running"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="workflow_jobs"
    )
    kind = models.CharField(max_length=100)
    state = models.CharField(max_length=16, choices=State.choices, default=State.PENDING)
    idempotency_key = models.CharField(max_length=200)
    payload_reference = models.CharField(max_length=500, blank=True)
    requested_action = models.CharField(max_length=80, blank=True)
    requested_stage = models.CharField(max_length=40, blank=True)
    workflow_version = models.CharField(max_length=80, blank=True)
    pipeline_version = models.CharField(max_length=80, blank=True)
    input_snapshot_hash = models.CharField(max_length=64, blank=True)
    error_code = models.CharField(max_length=80, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "kind", "idempotency_key"],
                name="workflow_job_idempotency_uniq",
            )
        ]
        indexes = [models.Index(fields=["state", "created_at"])]

    def clean(self) -> None:
        if not re.fullmatch(r"[a-z][a-z0-9_-]{2,99}", self.kind):
            raise ValidationError({"kind": "Invalid workflow job kind"})
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,199}", self.idempotency_key):
            raise ValidationError({"idempotency_key": "Invalid opaque idempotency key"})
        if self.requested_action and not re.fullmatch(
            r"[a-z][a-z0-9_-]{2,79}", self.requested_action
        ):
            raise ValidationError({"requested_action": "Invalid requested action"})
        if self.requested_stage and not re.fullmatch(
            r"[a-z][a-z0-9_-]{1,39}", self.requested_stage
        ):
            raise ValidationError({"requested_stage": "Invalid stage key"})
        if self.pipeline_version and not re.fullmatch(
            r"[a-z0-9][a-z0-9._-]{0,79}", self.pipeline_version
        ):
            raise ValidationError({"pipeline_version": "Invalid pipeline version"})
        if self.workflow_version and not re.fullmatch(
            r"[a-z0-9][a-z0-9._-]{0,79}", self.workflow_version
        ):
            raise ValidationError({"workflow_version": "Invalid workflow version"})
        if self.requested_stage and not self.workflow_version:
            raise ValidationError(
                {"workflow_version": "A staged job requires an exact workflow version"}
            )
        if bool(self.requested_stage) != bool(self.pipeline_version):
            raise ValidationError(
                {"pipeline_version": "Stage and pipeline version must be configured together"}
            )
        if self.input_snapshot_hash and not re.fullmatch(r"[0-9a-f]{64}", self.input_snapshot_hash):
            raise ValidationError({"input_snapshot_hash": "Expected a SHA-256 hex digest"})

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class OutboxEvent(UUIDTimeStampedModel):
    SAFE_PAYLOAD_KEYS = frozenset(
        {
            "correlation_id",
            "idempotency_key",
            "object_reference",
            "requested_action",
            "workflow_version",
            "stage_key",
            "pipeline_version",
            "callback_route",
        }
    )
    aggregate_type = models.CharField(max_length=100)
    aggregate_id = models.UUIDField()
    event_type = models.CharField(max_length=160)
    payload = models.JSONField(default=dict, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    attempt_count = models.PositiveIntegerField(default=0)

    class Meta:
        indexes = [models.Index(fields=["published_at", "created_at"])]

    def clean(self) -> None:
        if not re.fullmatch(r"hipercare\.[a-z0-9_.]+\.v1", self.event_type):
            raise ValidationError(
                {"event_type": "Event type must use the versioned HiPerCare namespace"}
            )
        if not isinstance(self.payload, dict):
            raise ValidationError({"payload": "Outbox payload must be an object"})
        unsupported = {
            key
            for key in self.payload
            if key not in self.SAFE_PAYLOAD_KEYS and not key.endswith("_id")
        }
        if unsupported:
            raise ValidationError(
                {"payload": f"Outbox payload contains unsupported keys: {sorted(unsupported)}"}
            )
        if any(not isinstance(value, (bool, int, str)) for value in self.payload.values()):
            raise ValidationError(
                {"payload": "Outbox payload values must be opaque scalar metadata"}
            )
        callback_route = self.payload.get("callback_route")
        if callback_route and not re.fullmatch(
            r"/internal/v1/workflow-jobs/[0-9a-f-]{36}/callbacks",
            str(callback_route),
        ):
            raise ValidationError({"payload": "Invalid internal callback route"})

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class WorkflowCallbackReceipt(UUIDTimeStampedModel):
    class Outcome(models.TextChoices):
        STARTED = "started", "Started"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="workflow_callback_receipts",
    )
    job = models.ForeignKey(
        WorkflowJob,
        on_delete=models.PROTECT,
        related_name="callback_receipts",
    )
    external_event_id = models.UUIDField(unique=True)
    idempotency_key = models.CharField(max_length=200)
    workflow_version = models.CharField(max_length=80)
    outcome = models.CharField(max_length=16, choices=Outcome.choices)
    error_code = models.CharField(max_length=80, blank=True)
    retryable = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["job", "idempotency_key"],
                name="workflow_callback_idempotency_uniq",
            )
        ]

    def clean(self) -> None:
        errors: dict[str, str] = {}
        if self.job_id and self.organization_id != self.job.organization_id:
            errors["organization"] = "Callback and job organizations must match"
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", self.workflow_version):
            errors["workflow_version"] = "Invalid workflow version"
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,199}", self.idempotency_key):
            errors["idempotency_key"] = "Invalid opaque idempotency key"
        if self.outcome == self.Outcome.FAILED:
            if not re.fullmatch(r"[a-z][a-z0-9_.-]{2,79}", self.error_code):
                errors["error_code"] = "A failed callback requires a sanitized error code"
        elif self.error_code:
            errors["error_code"] = "Only a failed callback may include an error code"
        if self.retryable and self.outcome != self.Outcome.FAILED:
            errors["retryable"] = "Only a failed callback may be retryable"
        if errors:
            raise ValidationError(errors)

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)
