from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from hipercare.common.models import UUIDTimeStampedModel
from hipercare.jobs.models import AsyncJob
from hipercare.organizations.models import Organization
from hipercare.patients.models import Patient


class AIRecommendation(UUIDTimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="ai_recommendations"
    )
    patient = models.ForeignKey(
        Patient, on_delete=models.PROTECT, related_name="ai_recommendations"
    )
    job = models.OneToOneField(AsyncJob, on_delete=models.PROTECT, related_name="recommendation")
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    use_case = models.CharField(max_length=100)
    schema_version = models.CharField(max_length=24)
    input_snapshot_hash = models.CharField(max_length=128)
    structured_output = models.JSONField()
    evidence_references = models.JSONField(default=list, blank=True)
    provider = models.CharField(max_length=80)
    model_version = models.CharField(max_length=120)
    prompt_version = models.CharField(max_length=80)
    validator_versions = models.JSONField(default=list)
    execution_runtime = models.CharField(max_length=80, default="disabled")
    execution_runtime_version = models.CharField(max_length=80, blank=True)
    pipeline_stage = models.CharField(max_length=40, blank=True)
    pipeline_version = models.CharField(max_length=80, blank=True)
    skill_versions = models.JSONField(default=list, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="reviewed_ai_recommendations",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.CharField(max_length=240, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(status="draft")
                | (Q(reviewed_by__isnull=False) & Q(reviewed_at__isnull=False)),
                name="review_required_for_ai_decision",
            )
        ]
        indexes = [models.Index(fields=["organization", "patient", "created_at"])]

    def clean(self) -> None:
        if self.patient_id and self.organization_id != self.patient.organization_id:
            raise ValidationError("Patient and recommendation organizations must match")
        if self.job_id and self.organization_id != self.job.organization_id:
            raise ValidationError("Job and recommendation organizations must match")
        if self.job_id and self.job.job_type != AsyncJob.Type.AI_DRAFT_DOCUMENTATION_V1:
            raise ValidationError("AI recommendation requires an AI documentation job")
        if self.status != self.Status.DRAFT and (not self.reviewed_by_id or not self.reviewed_at):
            raise ValidationError(
                "A clinician review is required before accepting or rejecting a draft"
            )
        if self.status == self.Status.DRAFT and (self.reviewed_by_id or self.reviewed_at):
            raise ValidationError("A draft cannot contain a completed review")
        if self.status == self.Status.REJECTED and not self.rejection_reason:
            raise ValidationError("A rejected draft requires a coded rejection reason")
        if self.status == self.Status.ACCEPTED and self.rejection_reason:
            raise ValidationError("An accepted draft cannot contain a rejection reason")
        if self.execution_runtime != "disabled" and not all(
            (self.execution_runtime_version, self.pipeline_stage, self.pipeline_version)
        ):
            raise ValidationError(
                "Enabled AI execution requires runtime, stage, and pipeline version provenance"
            )

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)
