"""At-least-once delivery, bounded reconciliation and dispatch-ID fencing.

A broker confirmation is not proof a worker claimed a job. Unacknowledged
intents remain due. Publish/claim/recovery all serialize on the job first.
"""

from datetime import timedelta
from uuid import uuid4

from django.db import transaction
from django.db.models import Exists, F, OuterRef, Q
from django.utils import timezone

from .models import AsyncJob, JobDelivery
from .registry import resolve_job_definition
from .services import (
    _audit_job,
    _cancel_locked_job,
    _locked_jobs,
    _publish_after_commit,
    mark_job_failed,
)


def publish_delivery(*, job_id, dispatch_id, publisher):
    now = timezone.now()
    with transaction.atomic():
        job = _locked_jobs(job_id).filter(pk=job_id).first()
        if job is None or job.dispatch_id != dispatch_id or job.state != AsyncJob.State.QUEUED:
            return
        delivery = JobDelivery.objects.select_for_update().filter(dispatch_id=dispatch_id).first()
        if delivery is None or delivery.acknowledged_at or delivery.available_at > now:
            return
        if delivery.attempt_count >= 5:
            mark_job_failed(
                job_id=job.id,
                tenant_id=job.organization_id,
                dispatch_id=dispatch_id,
                classification=AsyncJob.ErrorClassification.TRANSIENT,
                error_code="dispatch_attempts_exhausted",
                source="dispatcher",
            )
            return
        try:
            definition = resolve_job_definition(job.job_type)
        except ValueError:
            mark_job_failed(
                job_id=job.id,
                tenant_id=job.organization_id,
                dispatch_id=dispatch_id,
                classification=AsyncJob.ErrorClassification.PERMANENT,
                error_code="unknown_job_type",
                source="dispatcher",
            )
            return
        delivery.attempt_count += 1
        # Publish lease persists before network I/O. A crashed publisher can be
        # replaced after the bound; duplicate delivery remains harmless.
        delivery.available_at = now + timedelta(seconds=60)
        delivery.save()
    try:
        publisher.signature(
            definition.task_name,
            kwargs={
                "job_id": str(job.id),
                "tenant_id": str(job.organization_id),
                "correlation_id": str(job.correlation_id),
            },
        ).apply_async(
            task_id=str(dispatch_id), queue=definition.queue, routing_key=definition.queue
        )
    except Exception:
        # Never store/log exception text, broker URLs, credentials or body.
        JobDelivery.objects.filter(dispatch_id=dispatch_id).update(
            last_error="broker_publish_failed"
        )


def reconcile_jobs(*, limit=100, publisher=None, adopt_legacy=False):
    """One bounded pass; operator schedules this, never migration/startup magic."""
    if type(limit) is not int or not 1 <= limit <= 1000:
        raise ValueError("Invalid reconciliation batch")
    if publisher is None:
        from hipercare_core.celery import app as publisher
    now = timezone.now()
    recovered = 0
    adopted = 0
    if adopt_legacy:
        intents = JobDelivery.objects.filter(dispatch_id=OuterRef("dispatch_id"))
        missing = list(
            AsyncJob.objects.filter(state=AsyncJob.State.QUEUED)
            .annotate(has_delivery=Exists(intents))
            .filter(has_delivery=False)
            .order_by("created_at")
            .values_list("pk", flat=True)[:limit]
        )
        for job_id in missing:
            with transaction.atomic():
                job = _locked_jobs(job_id).get(pk=job_id)
                if job.state == AsyncJob.State.QUEUED:
                    _publish_after_commit(job, delay_seconds=1)
                    adopted += 1
    expired = list(
        AsyncJob.objects.filter(
            Q(lease_expires_at__lte=now) | Q(lease_expires_at__isnull=True),
            state=AsyncJob.State.RUNNING,
        )
        .order_by("lease_expires_at")
        .values_list("pk", flat=True)[:limit]
    )
    for job_id in expired:
        with transaction.atomic():
            job = _locked_jobs(job_id).get(pk=job_id)
            if job.state != AsyncJob.State.RUNNING or (
                job.lease_expires_at is not None and job.lease_expires_at > now
            ):
                continue
            if job.cancellation_requested_at:
                _cancel_locked_job(job, source="reconciler")
                continue
            if job.attempt_count >= 4 * (job.manual_retry_count + 1):
                mark_job_failed(
                    job_id=job.id,
                    tenant_id=job.organization_id,
                    dispatch_id=job.dispatch_id,
                    classification=AsyncJob.ErrorClassification.TRANSIENT,
                    error_code="job_attempts_exhausted",
                    source="reconciler",
                )
                continue
            job.state = AsyncJob.State.QUEUED
            job.progress = 0
            job.dispatch_id = uuid4()  # Fences old completions and late deliveries.
            job.lease_expires_at = None
            job.save()
            _publish_after_commit(job, delay_seconds=1)
            _audit_job(job, "async_job.lease_recovered", "queued", source="reconciler")
            recovered += 1
    due = list(
        JobDelivery.objects.filter(
            acknowledged_at__isnull=True,
            available_at__lte=now,
            job__state=AsyncJob.State.QUEUED,
            dispatch_id=F("job__dispatch_id"),
        )
        .order_by("available_at")
        .values_list("job_id", "dispatch_id")[:limit]
    )
    for job_id, dispatch_id in due:
        publish_delivery(job_id=job_id, dispatch_id=dispatch_id, publisher=publisher)
    return {"recovered": recovered, "adopted": adopted, "examined_deliveries": len(due)}
