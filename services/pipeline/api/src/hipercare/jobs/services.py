from __future__ import annotations

import logging
from functools import partial
from uuid import UUID, uuid4

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from hipercare_core.celery import app as celery_app

from hipercare.audit.context import correlation_id as correlation_id_context
from hipercare.audit.models import AuditEvent
from hipercare.capabilities.models import DeploymentConfiguration
from hipercare.capabilities.services import effective_capabilities
from hipercare.organizations.models import Membership, Organization

from .models import AsyncJob
from .registry import JobDefinition, resolve_job_definition

logger = logging.getLogger(__name__)

TERMINAL_STATES = frozenset(
    {
        AsyncJob.State.SUCCEEDED,
        AsyncJob.State.FAILED,
        AsyncJob.State.CANCELLED,
        AsyncJob.State.NEEDS_REVIEW,
    }
)


def _request_correlation_id() -> UUID:
    try:
        return UUID(correlation_id_context.get())
    except TypeError, ValueError:
        return uuid4()


def _audit_job(job: AsyncJob, action: str, outcome: str, *, source: str) -> None:
    AuditEvent.objects.create(
        actor_id=str(job.requested_by_id),
        organization_id=job.organization_id,
        action=action,
        resource_type="async_job",
        resource_id=job.id,
        outcome=outcome,
        correlation_id=job.correlation_id,
        metadata={"job_id": str(job.id), "source": source},
    )


def _active_memberships(user: AbstractBaseUser, organization: Organization) -> list[Membership]:
    return list(
        Membership.objects.filter(
            user=user,
            organization=organization,
            organization__is_active=True,
            is_active=True,
        )
    )


def authorize_job_request(
    *,
    user: AbstractBaseUser,
    organization: Organization,
    definition: JobDefinition,
) -> None:
    try:
        configuration = DeploymentConfiguration.objects.get(organization=organization)
    except DeploymentConfiguration.DoesNotExist:
        configuration = None
    for membership in _active_memberships(user, organization):
        if definition.required_capabilities.issubset(
            effective_capabilities(membership, configuration)
        ):
            return
    raise PermissionDenied("Asynchronous job access is not permitted")


def authorize_job_access(*, user: AbstractBaseUser, job: AsyncJob) -> None:
    try:
        definition = resolve_job_definition(job.job_type)
    except ValueError as exc:
        raise PermissionDenied("Asynchronous job access is not permitted") from exc
    authorize_job_request(user=user, organization=job.organization, definition=definition)
    roles = {membership.role for membership in _active_memberships(user, job.organization)}
    if job.requested_by_id != user.pk and Membership.Role.ADMINISTRATOR not in roles:
        raise PermissionDenied("Asynchronous job access is not permitted")


def _publish_async_job(job_id: UUID, dispatch_id: UUID) -> None:
    job = AsyncJob.objects.filter(id=job_id, dispatch_id=dispatch_id).first()
    if job is None or job.state != AsyncJob.State.QUEUED:
        return
    definition = resolve_job_definition(job.job_type)
    try:
        celery_app.signature(
            definition.task_name,
            kwargs={
                "job_id": str(job.id),
                "tenant_id": str(job.organization_id),
                "correlation_id": str(job.correlation_id),
            },
        ).apply_async(
            task_id=str(job.dispatch_id),
            queue=definition.queue,
            routing_key=definition.queue,
        )
    except Exception:
        logger.error("Celery publish failed job_id=%s", job.id)
        mark_job_failed(
            job_id=job.id,
            tenant_id=job.organization_id,
            dispatch_id=job.dispatch_id,
            classification=AsyncJob.ErrorClassification.TRANSIENT,
            error_code="broker_publish_failed",
            source="dispatcher",
        )


def _publish_after_commit(job: AsyncJob) -> None:
    transaction.on_commit(partial(_publish_async_job, job.id, job.dispatch_id))


def create_document_processing_job(
    *,
    user: AbstractBaseUser,
    organization: Organization,
    idempotency_key: str,
    input_reference: str,
) -> tuple[AsyncJob, bool]:
    if not settings.HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING:
        raise ValidationError("Document processing is disabled by deployment policy")
    if not input_reference.startswith("urn:hipercare:synthetic-document:"):
        raise ValidationError("Only synthetic document references are currently accepted")
    definition = resolve_job_definition(AsyncJob.Type.DOCUMENT_TEXT_EXTRACTION_V1)
    authorize_job_request(user=user, organization=organization, definition=definition)

    with transaction.atomic():
        job, created = AsyncJob.objects.get_or_create(
            organization=organization,
            job_type=definition.job_type,
            idempotency_key=idempotency_key,
            defaults={
                "requested_by": user,
                "input_reference": input_reference,
                "correlation_id": _request_correlation_id(),
            },
        )
        job = AsyncJob.objects.select_for_update().get(pk=job.pk)
        if not created and (
            job.requested_by_id != user.pk or job.input_reference != input_reference
        ):
            raise ValidationError("Idempotency key was reused with different parameters")
        if created:
            _audit_job(job, "async_job.requested", "queued", source="core-api")
            _publish_after_commit(job)
    return job, created


def request_job_cancellation(*, user: AbstractBaseUser, job_id: UUID) -> AsyncJob:
    with transaction.atomic():
        job = AsyncJob.objects.select_for_update().select_related("organization").get(id=job_id)
        authorize_job_access(user=user, job=job)
        if job.state in TERMINAL_STATES:
            return job
        now = timezone.now()
        job.cancellation_requested_at = now
        if job.state == AsyncJob.State.QUEUED:
            job.state = AsyncJob.State.CANCELLED
            job.finished_at = now
            _audit_job(job, "async_job.cancelled", "cancelled", source="core-api")
        else:
            _audit_job(job, "async_job.cancellation_requested", "accepted", source="core-api")
        job.save()
        return job


def retry_failed_job(*, user: AbstractBaseUser, job_id: UUID) -> AsyncJob:
    with transaction.atomic():
        job = AsyncJob.objects.select_for_update().select_related("organization").get(id=job_id)
        authorize_job_access(user=user, job=job)
        definition = resolve_job_definition(job.job_type)
        if (
            job.state != AsyncJob.State.FAILED
            or job.error_classification != AsyncJob.ErrorClassification.TRANSIENT
        ):
            raise ValidationError("Only transiently failed jobs may be retried")
        if job.manual_retry_count >= definition.max_manual_retries:
            raise ValidationError("The manual retry limit has been reached")
        job.state = AsyncJob.State.QUEUED
        job.progress = 0
        job.dispatch_id = uuid4()
        job.manual_retry_count += 1
        job.error_classification = AsyncJob.ErrorClassification.NONE
        job.error_code = ""
        job.output_reference = ""
        job.review_state = AsyncJob.ReviewState.NOT_REQUIRED
        job.started_at = None
        job.finished_at = None
        job.cancellation_requested_at = None
        job.save()
        _audit_job(job, "async_job.retry_requested", "queued", source="core-api")
        _publish_after_commit(job)
        return job


def claim_job(
    *,
    job_id: UUID,
    tenant_id: UUID,
    correlation_id: UUID,
    dispatch_id: UUID,
) -> AsyncJob | None:
    with transaction.atomic():
        job = (
            AsyncJob.objects.select_for_update()
            .filter(
                id=job_id,
                organization_id=tenant_id,
                correlation_id=correlation_id,
                dispatch_id=dispatch_id,
            )
            .first()
        )
        if job is None or job.state in TERMINAL_STATES:
            return None
        if job.cancellation_requested_at is not None:
            _cancel_locked_job(job, source="celery")
            return None
        job.state = AsyncJob.State.RUNNING
        job.progress = max(job.progress, 5)
        job.attempt_count += 1
        job.started_at = job.started_at or timezone.now()
        job.error_classification = AsyncJob.ErrorClassification.NONE
        job.error_code = ""
        job.save()
        _audit_job(job, "async_job.started", "running", source="celery")
        return job


def advance_job(
    *,
    job_id: UUID,
    tenant_id: UUID,
    dispatch_id: UUID,
    progress: int,
) -> bool:
    with transaction.atomic():
        job = (
            AsyncJob.objects.select_for_update()
            .filter(id=job_id, organization_id=tenant_id, dispatch_id=dispatch_id)
            .first()
        )
        if job is None or job.state != AsyncJob.State.RUNNING:
            return False
        if job.cancellation_requested_at is not None:
            _cancel_locked_job(job, source="celery")
            return False
        job.progress = max(job.progress, min(progress, 99))
        job.save()
        return True


def complete_job_for_review(
    *,
    job_id: UUID,
    tenant_id: UUID,
    dispatch_id: UUID,
    output_reference: str,
) -> None:
    with transaction.atomic():
        job = (
            AsyncJob.objects.select_for_update()
            .filter(
                id=job_id,
                organization_id=tenant_id,
                dispatch_id=dispatch_id,
            )
            .first()
        )
        if job is None or job.state != AsyncJob.State.RUNNING:
            return
        if job.cancellation_requested_at is not None:
            _cancel_locked_job(job, source="celery")
            return
        job.state = AsyncJob.State.NEEDS_REVIEW
        job.progress = 100
        job.output_reference = output_reference
        job.review_state = AsyncJob.ReviewState.PENDING
        job.finished_at = timezone.now()
        job.save()
        _audit_job(job, "async_job.processing_completed", "needs_review", source="celery")


def prepare_job_retry(
    *,
    job_id: UUID,
    tenant_id: UUID,
    dispatch_id: UUID,
    error_code: str,
) -> None:
    with transaction.atomic():
        job = (
            AsyncJob.objects.select_for_update()
            .filter(
                id=job_id,
                organization_id=tenant_id,
                dispatch_id=dispatch_id,
                state=AsyncJob.State.RUNNING,
            )
            .first()
        )
        if job is None:
            return
        job.state = AsyncJob.State.QUEUED
        job.progress = 0
        job.error_classification = AsyncJob.ErrorClassification.TRANSIENT
        job.error_code = error_code
        job.save()
        _audit_job(job, "async_job.delivery_retry", "queued", source="celery")


def mark_job_failed(
    *,
    job_id: UUID,
    tenant_id: UUID,
    dispatch_id: UUID,
    classification: str,
    error_code: str,
    source: str,
) -> None:
    with transaction.atomic():
        job = (
            AsyncJob.objects.select_for_update()
            .filter(
                id=job_id,
                organization_id=tenant_id,
                dispatch_id=dispatch_id,
            )
            .first()
        )
        if job is None or job.state in TERMINAL_STATES:
            return
        job.state = AsyncJob.State.FAILED
        job.error_classification = classification
        job.error_code = error_code
        job.finished_at = timezone.now()
        job.save()
        _audit_job(job, "async_job.failed", "failed", source=source)


def _cancel_locked_job(job: AsyncJob, *, source: str) -> None:
    now = timezone.now()
    job.state = AsyncJob.State.CANCELLED
    job.finished_at = now
    job.cancellation_requested_at = job.cancellation_requested_at or now
    job.save()
    _audit_job(job, "async_job.cancelled", "cancelled", source=source)
