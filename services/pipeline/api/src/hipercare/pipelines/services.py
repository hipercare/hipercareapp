"""Private no-model lifecycle. Public chart access is exclusively a wire boundary."""

from uuid import UUID

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone
from pipeline_sdk import (
    SYNTHETIC_DEFINITION,
    SYNTHETIC_INPUT,
    digest,
    resolve_definition,
    review_statement,
    synthetic_draft,
    validate_draft,
)

from hipercare.jobs.models import AsyncJob
from hipercare.jobs.operations import enforce_pending_capacity
from hipercare.jobs.services import (
    _audit_job,
    _execution_current,
    _locked_jobs,
    _publish_after_commit,
    complete_job_for_review,
)
from hipercare.organizations.models import Organization

from .models import (
    DefinitionVersion,
    InvalidationReceipt,
    PipelineDraft,
    PipelineEvent,
    PipelineRun,
    PipelineStep,
    ProposedClinicalUpdate,
    ReviewDecision,
)
from .policy import authorize_run, authorize_synthetic


class PipelineConflict(ValueError):
    pass


def event(run, event_type):
    allowed = {"requested", "step_completed", "draft_ready", "reviewed", "invalidated"}
    if event_type not in allowed:
        raise ValueError("invalid_pipeline_event")
    previous = run.events.order_by("-sequence").first()
    sequence = previous.sequence + 1 if previous else 1
    previous_hash = previous.content_hash if previous else ""
    body = {
        "schema_version": "1.0.0",
        "run_id": str(run.id),
        "tenant_id": str(run.job.organization_id),
        "correlation_id": str(run.job.correlation_id),
        "sequence": sequence,
        "event_type": f"hipercare.pipeline.{event_type}.v1",
        "previous_hash": previous_hash,
        "classification": "restricted-identifiers",
    }
    PipelineEvent.objects.create(
        run=run,
        sequence=sequence,
        event_type=body["event_type"],
        previous_hash=previous_hash,
        content_hash=digest(body),
    )
    _audit_job(run.job, body["event_type"], event_type, source="pipeline")


def create_run(*, user, organization_id, idempotency_key):
    # UUID-only key; the public synthetic request accepts no patient/content fields.
    key = str(UUID(str(idempotency_key)))
    definition = SYNTHETIC_DEFINITION
    with transaction.atomic():
        authorize_synthetic(user=user, organization_id=organization_id)
        organization = Organization.objects.get(pk=organization_id)
        pinned, _ = DefinitionVersion.objects.get_or_create(
            key=definition.key,
            version=definition.version,
            defaults={"content_hash": definition.content_hash, "manifest": definition.manifest()},
        )
        if (
            pinned.content_hash != definition.content_hash
            or pinned.manifest != definition.manifest()
        ):
            raise PipelineConflict("pipeline_definition_changed")
        request_hash = digest(
            {
                "actor": str(user.pk),
                "tenant": str(organization_id),
                "definition": definition.content_hash,
                "input": digest(SYNTHETIC_INPUT),
            }
        )
        job, created = AsyncJob.objects.get_or_create(
            organization=organization,
            job_type=AsyncJob.Type.SYNTHETIC_PIPELINE_V1,
            idempotency_key=key,
            defaults={"requested_by": user, "input_reference": f"urn:hipercare:object:{key}"},
        )
        job = AsyncJob.objects.select_for_update().get(pk=job.pk)
        if not created:
            run = PipelineRun.objects.get(job=job)
            authorize_run(user=user, run=run)
            if run.request_hash != request_hash:
                raise PipelineConflict("idempotency_conflict")
            return run, False
        enforce_pending_capacity(organization_id)
        run = PipelineRun.objects.create(
            job=job,
            definition=pinned,
            input_hash=digest(SYNTHETIC_INPUT),
            request_hash=request_hash,
        )
        for key in definition.steps:
            PipelineStep.objects.create(run=run, key=key, input_hash=run.input_hash)
        event(run, "requested")
        _publish_after_commit(job)
        return run, True


def lock_run(run_id):
    job_id = PipelineRun.objects.values_list("job_id", flat=True).get(pk=run_id)
    job = _locked_jobs(job_id).get(pk=job_id)
    run = PipelineRun.objects.select_for_update().select_related("definition").get(pk=run_id)
    run.job = job
    return run


def _definition(run):
    pinned = run.definition
    definition = resolve_definition(pinned.key, pinned.version, pinned.content_hash)
    if pinned.manifest != definition.manifest() or run.input_hash != digest(SYNTHETIC_INPUT):
        raise PipelineConflict("pipeline_input_or_definition_changed")
    return definition


def execute_step(*, run_id, dispatch_id, step_key):
    with transaction.atomic():
        run = lock_run(run_id)
        job = run.job
        if (
            job.dispatch_id != dispatch_id
            or job.state != AsyncJob.State.RUNNING
            or job.cancellation_requested_at is not None
            or not _execution_current(job)
        ):
            return False
        authorize_run(user=job.requested_by, run=run)
        definition = _definition(run)
        if step_key not in definition.steps:
            raise PipelineConflict("unknown_pipeline_step")
        step = PipelineStep.objects.select_for_update().get(run=run, key=step_key)
        if step.input_hash != run.input_hash:
            raise PipelineConflict("step_input_changed")
        if step.completed_at:
            expected = (
                run.input_hash
                if step_key == "validate-input"
                else digest(synthetic_draft(run.input_hash))
            )
            if step.output_hash != expected:
                raise PipelineConflict("step_output_changed")
            return True
        index = definition.steps.index(step_key)
        if run.steps.filter(key__in=definition.steps[:index], completed_at__isnull=True).exists():
            raise PipelineConflict("step_order_conflict")
        if step.attempt_count >= definition.safety.max_attempts:
            raise PipelineConflict("step_attempts_exhausted")
        step.attempt_count += 1
        if step_key == "validate-input":
            step.output_hash = run.input_hash
        else:
            content = synthetic_draft(run.input_hash)
            validate_draft(content)
            step.output_hash = digest(content)
            PipelineDraft.objects.create(run=run, content=content, content_hash=step.output_hash)
        authorize_run(user=job.requested_by, run=run)
        step.completed_at = timezone.now()
        step.save()
        event(run, "step_completed")
        return True


def finish_run(*, run_id, dispatch_id):
    with transaction.atomic():
        run = lock_run(run_id)
        if (
            run.job.dispatch_id != dispatch_id
            or run.job.state != AsyncJob.State.RUNNING
            or run.job.cancellation_requested_at is not None
            or not _execution_current(run.job)
        ):
            return False
        authorize_run(user=run.job.requested_by, run=run)
        _definition(run)
        if run.steps.filter(completed_at__isnull=True).exists():
            raise PipelineConflict("pipeline_steps_incomplete")
        validate_draft(run.draft.content)
        if run.draft.content_hash != digest(run.draft.content):
            raise PipelineConflict("draft_hash_mismatch")
        complete_job_for_review(
            job_id=run.job_id,
            tenant_id=run.job.organization_id,
            dispatch_id=dispatch_id,
            output_reference=f"urn:hipercare:object:{run.draft.id}",
        )
        run.revision += 1
        run.save()
        event(run, "draft_ready")
        return True


def review_run(*, user, run_id, action, statement, expected_revision, idempotency_key):
    review_statement(action, statement)
    key = UUID(str(idempotency_key))
    request_hash = digest(
        {
            "action": action,
            "statement": statement,
            "revision": expected_revision,
            "actor": str(user.pk),
            "key": str(key),
        }
    )
    with transaction.atomic():
        run = lock_run(run_id)
        authorize_run(user=user, run=run)  # Even replay needs live object authority.
        _definition(run)
        existing = ReviewDecision.objects.filter(run=run).first()
        if existing:
            if existing.request_hash != request_hash:
                raise PipelineConflict("review_already_decided")
            return existing, False
        if type(expected_revision) is not int or expected_revision != run.revision:
            raise PipelineConflict("stale_run_revision")
        if run.job.state != AsyncJob.State.NEEDS_REVIEW:
            raise PipelineConflict("draft_not_reviewable")
        draft = run.draft
        validate_draft(draft.content)
        if draft.content_hash != digest(draft.content):
            raise PipelineConflict("draft_hash_mismatch")
        decision = ReviewDecision.objects.create(
            run=run,
            actor=user,
            action=action,
            statement=statement,
            expected_revision=expected_revision,
            idempotency_key=key,
            request_hash=request_hash,
            draft_hash=draft.content_hash,
        )
        if action != "reject":
            ProposedClinicalUpdate.objects.create(
                review=decision,
                content_hash=digest(
                    {
                        "review_id": str(decision.id),
                        "draft_hash": draft.content_hash,
                        "input_hash": run.input_hash,
                        "statement": statement,
                    }
                ),
            )
        # Succeeded means the synthetic computation/review, never chart promotion.
        run.job.state = AsyncJob.State.SUCCEEDED
        run.job.review_state = (
            AsyncJob.ReviewState.REJECTED if action == "reject" else AsyncJob.ReviewState.ACCEPTED
        )
        run.job.save()
        run.revision += 1
        run.save()
        event(run, "reviewed")
        return decision, True


def promote_proposal(*, user, run_id):
    with transaction.atomic():
        run = lock_run(run_id)
        authorize_run(user=user, run=run)
        # No clinical mapping/verified clinician contract/authority/terminology
        # approval exists. Not even a reviewed synthetic proposal can write.
        raise PipelineConflict("clinical_promotion_disabled")


def consume_invalidation(*, tenant_id, event_id, run_ids, reason):
    """Trusted adapter boundary only, not an authenticated webhook/Consent parser.

    Caller must authenticate the source and map exact dependencies. These local
    receipts NEVER authorize a read. No live consumer or invented EHR event is
    enabled; future EHR Consent/resource adapters must be separately reviewed.
    """
    tenant_id, event_id = UUID(str(tenant_id)), UUID(str(event_id))
    if reason not in {"authority_revoked", "input_changed"} or not 1 <= len(run_ids) <= 100:
        raise ValueError("invalid_invalidation")
    ids = sorted({str(UUID(str(value))) for value in run_ids})
    content_hash = digest({"tenant": str(tenant_id), "runs": ids, "reason": reason})
    with transaction.atomic():
        Organization.objects.select_for_update().get(pk=tenant_id)
        existing = InvalidationReceipt.objects.filter(
            tenant_id=tenant_id, event_id=event_id
        ).first()
        if existing:
            if existing.content_hash != content_hash:
                raise PipelineConflict("invalidation_replay_conflict")
            return False
        if PipelineRun.objects.filter(pk__in=ids, job__organization_id=tenant_id).count() != len(
            ids
        ):
            raise PermissionDenied("Invalidation tenant mismatch")
        for run_id in ids:
            run = lock_run(run_id)
            if run.job.organization_id != tenant_id:
                raise PermissionDenied("Invalidation tenant mismatch")
            if not run.invalidated_at:
                run.invalidated_at = timezone.now()
                run.invalidation_code = reason
                run.revision += 1
                run.save()
                if run.job.state in {AsyncJob.State.QUEUED, AsyncJob.State.RUNNING}:
                    run.job.cancellation_requested_at = timezone.now()
                    run.job.finished_at = timezone.now()
                    run.job.state = AsyncJob.State.CANCELLED
                    run.job.save()
                event(run, "invalidated")
        InvalidationReceipt.objects.create(
            tenant_id=tenant_id, event_id=event_id, content_hash=content_hash
        )
        return True
