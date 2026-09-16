from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import override_settings
from django.utils import timezone
from ehrfire_security.sessions import terminate_sessions
from hipercare.jobs.models import AsyncJob, JobDelivery
from hipercare.jobs.operations import CapacityExceeded, operational_snapshot
from hipercare.organizations.models import Membership, Organization
from hipercare.pipelines.services import create_run
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture(autouse=True)
def enabled():
    with override_settings(
        APP_ENV="test", HIPERCARE_ALLOW_SYNTHETIC_PIPELINES=True, HIPERCARE_PENDING_JOB_LIMIT=1
    ):
        yield


def context():
    user = get_user_model().objects.create_user(username=str(uuid4()))
    org = Organization.objects.create(slug=str(uuid4()), name="Synthetic ops")
    Membership.objects.create(user=user, organization=org, role="physician")
    return user, org


def test_backpressure_is_tenant_bound_atomic_and_does_not_block_replay():
    user, org = context()
    key = uuid4()
    with patch("hipercare.jobs.services._publish_async_job"):
        run, _ = create_run(user=user, organization_id=org.pk, idempotency_key=key)
        assert create_run(user=user, organization_id=org.pk, idempotency_key=key)[0].pk == run.pk
        with pytest.raises(CapacityExceeded):
            create_run(user=user, organization_id=org.pk, idempotency_key=uuid4())
        other, other_org = context()
        create_run(user=other, organization_id=other_org.pk, idempotency_key=uuid4())
    assert AsyncJob.objects.count() == 2 and JobDelivery.objects.count() == 2


def test_capacity_http_error_has_retry_and_no_store():
    user, org = context()
    client = APIClient()
    client.force_authenticate(user=user)
    with patch("hipercare.jobs.services._publish_async_job"):
        create_run(user=user, organization_id=org.pk, idempotency_key=uuid4())
    response = client.post(
        "/api/v1/synthetic-pipeline-runs/",
        {"organization_id": str(org.pk), "idempotency_key": str(uuid4())},
        format="json",
    )
    assert response.status_code == 429 and response["Retry-After"] == "60"
    assert response["Cache-Control"] == "no-store"


def test_operations_snapshot_only_exposes_bounded_aggregate_labels():
    user, org = context()
    with patch("hipercare.jobs.services._publish_async_job"):
        run, _ = create_run(user=user, organization_id=org.pk, idempotency_key=uuid4())
    report = operational_snapshot()
    assert report["due_deliveries"] == 1
    assert report["job_counts"]["queued"] == 1
    assert not report["broker_health_verified"] and not report["slo_evaluated"]
    for sensitive in (str(run.pk), str(org.pk), user.username, run.job.input_reference):
        assert sensitive not in str(report)
    AsyncJob.objects.filter(pk=run.job_id).update(
        state="running", lease_expires_at=timezone.now() - timedelta(seconds=1)
    )
    assert operational_snapshot()["expired_execution_leases"] == 1


def test_pipeline_session_termination_and_header_credential_isolation():
    user, org = context()
    client = APIClient()
    client.force_login(user)
    assert client.get("/api/v1/me/").status_code == 200
    terminate_sessions(user_id=user.pk, reason="incident")
    response = client.get(
        "/api/v1/me/",
        HTTP_AUTHORIZATION="Bearer not-a-session",
        HTTP_X_EHRFIRE_TENANT_ID=str(org.pk),
    )
    assert response.status_code == 401
    assert client.get("/api/v1/me/", HTTP_AUTHORIZATION="Bearer not-a-session").status_code == 403


def test_disposable_migration_graph_is_current():
    call_command("makemigrations", check=True, dry_run=True, verbosity=0)


def test_capacity_denial_rolls_back_manual_retry_and_dispatch_rotation():
    from hipercare.jobs.services import mark_job_failed, retry_failed_job

    user, org = context()
    with patch("hipercare.jobs.services._publish_async_job"):
        run, _ = create_run(user=user, organization_id=org.pk, idempotency_key=uuid4())
        mark_job_failed(
            job_id=run.job_id,
            tenant_id=org.pk,
            dispatch_id=run.job.dispatch_id,
            classification="transient",
            error_code="temporary_test_failure",
            source="test",
        )
        create_run(user=user, organization_id=org.pk, idempotency_key=uuid4())
    previous_dispatch = run.job.dispatch_id
    with pytest.raises(CapacityExceeded):
        retry_failed_job(user=user, job_id=run.job_id)
    run.job.refresh_from_db()
    assert run.job.state == AsyncJob.State.FAILED and run.job.manual_retry_count == 0
    assert run.job.dispatch_id == previous_dispatch
