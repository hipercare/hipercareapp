from __future__ import annotations

import re
import uuid

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from hipercare.common.models import UUIDTimeStampedModel
from hipercare.organizations.models import Organization

OPAQUE_REFERENCE_PATTERN = re.compile(
    r"^urn:hipercare:(?:object|synthetic-document|synthetic-document-result):"
    r"[A-Za-z0-9][A-Za-z0-9._:-]{0,239}$"
)


class AsyncJob(UUIDTimeStampedModel):
    class Type(models.TextChoices):
        SYNTHETIC_PIPELINE_V1 = "synthetic_pipeline_v1", "Synthetic no-model pipeline v1"
        AI_DRAFT_DOCUMENTATION_V1 = (
            "ai_draft_documentation_v1",
            "AI draft documentation v1",
        )
        DOCUMENT_TEXT_EXTRACTION_V1 = (
            "document_text_extraction_v1",
            "Document text extraction v1",
        )

    class State(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"
        NEEDS_REVIEW = "needs_review", "Needs review"

    class ErrorClassification(models.TextChoices):
        NONE = "", "None"
        TRANSIENT = "transient", "Transient"
        PERMANENT = "permanent", "Permanent"

    class ReviewState(models.TextChoices):
        NOT_REQUIRED = "not_required", "Not required"
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="async_jobs",
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="requested_async_jobs",
    )
    job_type = models.CharField(max_length=80, choices=Type.choices)
    state = models.CharField(max_length=16, choices=State.choices, default=State.QUEUED)
    progress = models.PositiveSmallIntegerField(default=0)
    idempotency_key = models.CharField(max_length=200)
    correlation_id = models.UUIDField(default=uuid.uuid4, editable=False)
    dispatch_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    manual_retry_count = models.PositiveSmallIntegerField(default=0)
    error_classification = models.CharField(
        max_length=16,
        choices=ErrorClassification.choices,
        blank=True,
        default=ErrorClassification.NONE,
    )
    error_code = models.CharField(max_length=80, blank=True)
    input_reference = models.CharField(max_length=300)
    output_reference = models.CharField(max_length=300, blank=True)
    review_state = models.CharField(
        max_length=16,
        choices=ReviewState.choices,
        default=ReviewState.NOT_REQUIRED,
    )
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    cancellation_requested_at = models.DateTimeField(null=True, blank=True)
    lease_expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "job_type", "idempotency_key"],
                name="async_job_idempotency_uniq",
            ),
            models.CheckConstraint(
                condition=Q(progress__lte=100),
                name="async_job_progress_lte_100",
            ),
        ]
        indexes = [
            models.Index(fields=["organization", "state", "created_at"]),
            models.Index(fields=["state", "updated_at"]),
        ]

    def clean(self) -> None:
        errors: dict[str, str] = {}
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,199}", self.idempotency_key):
            errors["idempotency_key"] = "Invalid opaque idempotency key"
        if not OPAQUE_REFERENCE_PATTERN.fullmatch(self.input_reference):
            errors["input_reference"] = "Expected an opaque HiPerCare object reference"
        if self.output_reference and not OPAQUE_REFERENCE_PATTERN.fullmatch(self.output_reference):
            errors["output_reference"] = "Expected an opaque HiPerCare object reference"
        if self.progress > 100:
            errors["progress"] = "Progress cannot exceed 100"
        if bool(self.error_classification) != bool(self.error_code):
            errors["error_code"] = "Error classification and sanitized code must be set together"
        if self.error_code and not re.fullmatch(r"[a-z][a-z0-9_.-]{2,79}", self.error_code):
            errors["error_code"] = "Invalid sanitized error code"
        if self.state == self.State.QUEUED and self.progress != 0:
            errors["progress"] = "A queued job must have zero progress"
        if self.state == self.State.RUNNING and self.started_at is None:
            errors["started_at"] = "A running job requires a start time"
        if self.state in {self.State.SUCCEEDED, self.State.NEEDS_REVIEW}:
            if self.progress != 100 or not self.output_reference or self.finished_at is None:
                errors["state"] = "A completed job requires progress, output, and finish time"
        if self.state == self.State.NEEDS_REVIEW and self.review_state != self.ReviewState.PENDING:
            errors["review_state"] = "A job needing review must have pending review state"
        if self.state == self.State.FAILED:
            if self.finished_at is None or not self.error_code:
                errors["state"] = "A failed job requires finish time and a sanitized error"
        if self.state == self.State.CANCELLED:
            if self.finished_at is None or self.cancellation_requested_at is None:
                errors["state"] = "A cancelled job requires cancellation and finish times"
        if errors:
            raise ValidationError(errors)

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class JobDelivery(UUIDTimeStampedModel):
    """Durable delivery intent, not a task payload or authoritative job result."""

    job = models.ForeignKey(AsyncJob, on_delete=models.PROTECT, related_name="deliveries")
    dispatch_id = models.UUIDField(unique=True)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    available_at = models.DateTimeField()
    last_error = models.CharField(max_length=80, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["acknowledged_at", "available_at"])]
