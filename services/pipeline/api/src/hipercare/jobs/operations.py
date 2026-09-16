"""Read-only aggregate health and tenant-first admission; no identifiers in reports."""

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.db.models import Count, F, Min, Q
from django.utils import timezone

from .models import AsyncJob, JobDelivery

PENDING_STATES = (AsyncJob.State.QUEUED, AsyncJob.State.RUNNING, AsyncJob.State.NEEDS_REVIEW)


class CapacityExceeded(ValidationError):
    pass


def enforce_pending_capacity(organization_id):
    """Caller holds the tenant lock and has inserted/requeued the candidate atomically."""
    limit = settings.HIPERCARE_PENDING_JOB_LIMIT
    if type(limit) is not int or not 1 <= limit <= 10_000:
        raise ImproperlyConfigured("Invalid pending-job capacity configuration")
    if (
        AsyncJob.objects.filter(organization_id=organization_id, state__in=PENDING_STATES).count()
        > limit
    ):
        raise CapacityExceeded("Pending job capacity reached")


def operational_snapshot():
    now = timezone.now()
    counts = dict(AsyncJob.objects.values_list("state").annotate(count=Count("pk")))
    # Bounded vocabulary: malformed/unknown stored states never become metric labels.
    by_state = {state: counts.get(state, 0) for state in AsyncJob.State.values}
    deliveries = JobDelivery.objects.filter(
        dispatch_id=F("job__dispatch_id"),
        job__state=AsyncJob.State.QUEUED,
        acknowledged_at__isnull=True,
    )
    oldest = deliveries.aggregate(oldest=Min("created_at"))["oldest"]
    return {
        "schema_version": "1.0.0",
        "classification": "aggregate-operations",
        "job_counts": by_state,
        "unacknowledged_deliveries": deliveries.count(),
        "due_deliveries": deliveries.filter(available_at__lte=now).count(),
        "expired_execution_leases": AsyncJob.objects.filter(
            Q(lease_expires_at__lte=now) | Q(lease_expires_at__isnull=True),
            state=AsyncJob.State.RUNNING,
        ).count(),
        "dispatch_exhausted": AsyncJob.objects.filter(
            error_code="dispatch_attempts_exhausted"
        ).count(),
        "oldest_delivery_age_seconds": max(0, int((now - oldest).total_seconds())) if oldest else 0,
        "broker_health_verified": False,
        "slo_evaluated": False,
    }
