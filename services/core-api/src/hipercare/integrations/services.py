from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction

from hipercare.organizations.models import Organization

from .models import OutboxEvent, WorkflowCallbackReceipt, WorkflowJob
from .workflow_registry import UnsupportedWorkflowVersion, resolve_workflow


def add_outbox_event(
    *,
    aggregate_type: str,
    aggregate_id: UUID,
    event_type: str,
    payload: Mapping[str, Any],
) -> OutboxEvent:
    """Persist an opaque-ID event in the caller's transaction; publishing is asynchronous."""
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("Outbox events must be created inside transaction.atomic()")
    return OutboxEvent.objects.create(
        aggregate_type=aggregate_type,
        aggregate_id=aggregate_id,
        event_type=event_type,
        payload=dict(payload),
    )


def enqueue_workflow_job(
    *,
    organization: Organization,
    kind: str,
    idempotency_key: str,
    requested_action: str,
    workflow_version: str,
    requested_stage: str = "",
    pipeline_version: str = "",
    input_snapshot_hash: str = "",
) -> WorkflowJob:
    """Create one durable job and its opaque n8n event in the same transaction."""
    if not settings.HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE:
        raise ValidationError("Workflow enqueue is disabled by deployment policy")
    try:
        definition = resolve_workflow(workflow_version)
    except UnsupportedWorkflowVersion as exc:
        raise ValidationError(str(exc)) from exc
    if (
        kind != definition.job_kind
        or requested_action != definition.requested_action
        or requested_stage != definition.stage_key
    ):
        raise ValidationError("Job parameters do not match the registered workflow version")

    with transaction.atomic():
        job, created = WorkflowJob.objects.get_or_create(
            organization=organization,
            kind=kind,
            idempotency_key=idempotency_key,
            defaults={
                "requested_action": requested_action,
                "requested_stage": requested_stage,
                "workflow_version": workflow_version,
                "pipeline_version": pipeline_version,
                "input_snapshot_hash": input_snapshot_hash,
            },
        )
        job = WorkflowJob.objects.select_for_update().get(pk=job.pk)
        expected = (
            requested_action,
            requested_stage,
            workflow_version,
            pipeline_version,
            input_snapshot_hash,
        )
        recorded = (
            job.requested_action,
            job.requested_stage,
            job.workflow_version,
            job.pipeline_version,
            job.input_snapshot_hash,
        )
        if not created and recorded != expected:
            raise ValidationError("Workflow idempotency key was reused with different parameters")

        existing_event = OutboxEvent.objects.filter(
            aggregate_type="workflow_job",
            aggregate_id=job.id,
            event_type="hipercare.workflow.job.requested.v1",
        ).first()
        if existing_event is not None:
            return job

        payload = {
            "job_id": str(job.id),
            "idempotency_key": idempotency_key,
            "requested_action": requested_action,
            "workflow_version": workflow_version,
            "callback_route": f"/internal/v1/workflow-jobs/{job.id}/callbacks",
        }
        if requested_stage:
            payload["stage_key"] = requested_stage
            payload["pipeline_version"] = pipeline_version
        add_outbox_event(
            aggregate_type="workflow_job",
            aggregate_id=job.id,
            event_type="hipercare.workflow.job.requested.v1",
            payload=payload,
        )
    return job


@dataclass(frozen=True, slots=True)
class WorkflowCallback:
    job_id: UUID
    external_event_id: UUID
    idempotency_key: str
    workflow_version: str
    outcome: str
    error_code: str = ""
    retryable: bool = False


def apply_workflow_callback(callback: WorkflowCallback) -> WorkflowCallbackReceipt:
    """Apply an already authenticated callback with replay-safe state transitions."""
    with transaction.atomic():
        existing = (
            WorkflowCallbackReceipt.objects.select_related("job")
            .filter(external_event_id=callback.external_event_id)
            .first()
        )
        if existing is not None:
            comparable = (
                existing.job_id,
                existing.idempotency_key,
                existing.workflow_version,
                existing.outcome,
                existing.error_code,
                existing.retryable,
            )
            received = (
                callback.job_id,
                callback.idempotency_key,
                callback.workflow_version,
                callback.outcome,
                callback.error_code,
                callback.retryable,
            )
            if comparable != received:
                raise ValidationError("Callback event replay did not match the recorded event")
            return existing

        job = WorkflowJob.objects.select_for_update().filter(id=callback.job_id).first()
        if job is None:
            raise ValidationError("Workflow job was not found")
        if job.workflow_version != callback.workflow_version:
            raise ValidationError("Callback workflow version does not match the job")

        terminal_states = {
            WorkflowJob.State.SUCCEEDED,
            WorkflowJob.State.FAILED,
            WorkflowJob.State.CANCELLED,
        }
        target_states = {
            WorkflowCallbackReceipt.Outcome.STARTED: WorkflowJob.State.RUNNING,
            WorkflowCallbackReceipt.Outcome.SUCCEEDED: WorkflowJob.State.SUCCEEDED,
            WorkflowCallbackReceipt.Outcome.FAILED: WorkflowJob.State.FAILED,
        }
        target_state = target_states.get(callback.outcome)
        if target_state is None:
            raise ValidationError("Unsupported callback outcome")
        if job.state in terminal_states and job.state != target_state:
            raise ValidationError("A terminal workflow job cannot transition to this outcome")

        receipt = WorkflowCallbackReceipt.objects.create(
            organization_id=job.organization_id,
            job=job,
            external_event_id=callback.external_event_id,
            idempotency_key=callback.idempotency_key,
            workflow_version=callback.workflow_version,
            outcome=callback.outcome,
            error_code=callback.error_code,
            retryable=callback.retryable,
        )
        if job.state != target_state:
            job.state = target_state
            job.error_code = callback.error_code
            job.save(update_fields=["state", "error_code", "updated_at"])
        return receipt
