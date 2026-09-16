from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from pipeline_sdk import digest, resolve_definition, review_statement, validate_draft

from hipercare.common.models import UUIDTimeStampedModel
from hipercare.jobs.models import AsyncJob


class AppendOnlyQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise TypeError("Pipeline evidence is append-only")

    def delete(self):
        raise TypeError("Pipeline evidence is append-only")

    def bulk_create(self, *args, **kwargs):
        raise TypeError("Pipeline evidence requires validated individual writes")

    def bulk_update(self, *args, **kwargs):
        raise TypeError("Pipeline evidence is append-only")


class Evidence(UUIDTimeStampedModel):
    objects = models.Manager.from_queryset(AppendOnlyQuerySet)()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise TypeError("Pipeline evidence is append-only")
        self.full_clean()
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise TypeError("Pipeline evidence is append-only")


class DefinitionVersion(Evidence):
    key = models.CharField(max_length=80)
    version = models.CharField(max_length=24)
    content_hash = models.CharField(max_length=64)
    manifest = models.JSONField()

    def clean(self):
        try:
            definition = resolve_definition(self.key, self.version, self.content_hash)
            if definition.manifest() != self.manifest:
                raise ValueError
        except ValueError:
            raise ValidationError("Invalid immutable definition") from None

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["key", "version"], name="pipeline_definition_version_uniq"
            )
        ]


class PipelineRun(UUIDTimeStampedModel):
    job = models.OneToOneField(AsyncJob, on_delete=models.PROTECT, related_name="pipeline_run")
    definition = models.ForeignKey(DefinitionVersion, on_delete=models.PROTECT)
    input_hash = models.CharField(max_length=64)
    request_hash = models.CharField(max_length=64)
    revision = models.PositiveIntegerField(default=1)
    invalidated_at = models.DateTimeField(null=True, blank=True)
    invalidation_code = models.CharField(max_length=40, blank=True)


class PipelineStep(UUIDTimeStampedModel):
    run = models.ForeignKey(PipelineRun, on_delete=models.PROTECT, related_name="steps")
    key = models.CharField(max_length=80)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    input_hash = models.CharField(max_length=64)
    output_hash = models.CharField(max_length=64, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["run", "key"], name="pipeline_run_step_uniq")
        ]


class PipelineDraft(Evidence):
    run = models.OneToOneField(PipelineRun, on_delete=models.PROTECT, related_name="draft")
    schema_version = models.CharField(max_length=24, default="1.0.0")
    content = models.JSONField()
    content_hash = models.CharField(max_length=64)

    def clean(self):
        try:
            validate_draft(self.content)
            if self.schema_version != "1.0.0" or self.content_hash != digest(self.content):
                raise ValueError
        except ValueError:
            raise ValidationError("Invalid immutable draft") from None


class ReviewDecision(Evidence):
    run = models.OneToOneField(PipelineRun, on_delete=models.PROTECT, related_name="review")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(
        max_length=12, choices=[("accept", "Accept"), ("edit", "Edit"), ("reject", "Reject")]
    )
    statement = models.CharField(max_length=40)
    expected_revision = models.PositiveIntegerField()
    idempotency_key = models.UUIDField()
    request_hash = models.CharField(max_length=64)
    draft_hash = models.CharField(max_length=64)

    def clean(self):
        try:
            review_statement(self.action, self.statement)
        except ValueError:
            raise ValidationError("Invalid immutable review") from None
        if (
            self.actor_id != self.run.job.requested_by_id
            or self.draft_hash != self.run.draft.content_hash
        ):
            raise ValidationError("Invalid review provenance")


class ProposedClinicalUpdate(Evidence):
    """Submission intent only: no route, mapper, provider or promotion permission."""

    review = models.OneToOneField(ReviewDecision, on_delete=models.PROTECT, related_name="proposal")
    schema_version = models.CharField(max_length=24, default="1.0.0")
    content_hash = models.CharField(max_length=64)
    status = models.CharField(max_length=24, default="blocked")
    reason_code = models.CharField(max_length=80, default="clinical_mapping_not_approved")

    def clean(self):
        if (
            self.schema_version != "1.0.0"
            or self.status != "blocked"
            or self.reason_code != "clinical_mapping_not_approved"
            or self.review.action not in {"accept", "edit"}
        ):
            raise ValidationError("Clinical promotion is disabled")


class PipelineEvent(Evidence):
    run = models.ForeignKey(PipelineRun, on_delete=models.PROTECT, related_name="events")
    sequence = models.PositiveIntegerField()
    event_type = models.CharField(max_length=80)
    schema_version = models.CharField(max_length=24, default="1.0.0")
    previous_hash = models.CharField(max_length=64, blank=True)
    content_hash = models.CharField(max_length=64)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["run", "sequence"], name="pipeline_event_sequence_uniq")
        ]


class InvalidationReceipt(Evidence):
    tenant_id = models.UUIDField()
    event_id = models.UUIDField()
    content_hash = models.CharField(max_length=64)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["tenant_id", "event_id"], name="pipeline_invalidation_event_uniq"
            )
        ]
