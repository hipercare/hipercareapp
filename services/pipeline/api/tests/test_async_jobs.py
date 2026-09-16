from __future__ import annotations

from unittest.mock import patch
from uuid import uuid4

import pytest
from celery.exceptions import Retry
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.urls import reverse
from hipercare.capabilities.models import (
    Capability,
    CareSettingProfile,
    DeploymentConfiguration,
    DeploymentMode,
)
from hipercare.documents.tasks import TransientDocumentProcessingError, extract_document_text
from hipercare.jobs.models import AsyncJob, JobDelivery
from hipercare.jobs.services import (
    create_document_processing_job,
    mark_job_failed,
    request_job_cancellation,
)
from hipercare.organizations.models import Membership, Organization
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db(transaction=True)


def test_temporary_celery_queues_are_exclusive_for_rabbitmq_4_3() -> None:
    assert settings.CELERY_CONTROL_QUEUE_DURABLE is False
    assert settings.CELERY_CONTROL_QUEUE_EXCLUSIVE is True
    assert settings.CELERY_EVENT_QUEUE_DURABLE is False
    assert settings.CELERY_EVENT_QUEUE_EXCLUSIVE is True


def _authorized_context(
    slug: str = "synthetic-job-clinic",
) -> tuple[object, Organization]:
    organization = Organization.objects.create(slug=slug, name="Synthetic Job Clinic")
    user = get_user_model().objects.create_user(
        username=f"{slug}-physician",
        email=f"{slug}@example.invalid",
        password="synthetic-password",
    )
    Membership.objects.create(
        organization=organization,
        user=user,
        role=Membership.Role.PHYSICIAN,
    )
    DeploymentConfiguration.objects.create(
        organization=organization,
        mode=DeploymentMode.NATIVE,
        profile=CareSettingProfile.CLINIC,
        repository_key="native",
        jurisdiction_code="us",
        country_pack_version="foundation-1",
        enabled_capabilities=[
            Capability.CLINICAL_DOCUMENTS,
            Capability.AI_EXTRACTION,
        ],
        is_active=True,
    )
    return user, organization


def _create_job(user: object, organization: Organization) -> AsyncJob:
    token = uuid4()
    with patch("hipercare.jobs.services._publish_async_job"):
        job, created = create_document_processing_job(
            user=user,
            organization=organization,
            idempotency_key=f"synthetic-job-{token}",
            input_reference=f"urn:hipercare:synthetic-document:{token}",
        )
    assert created
    return job


def test_dispatch_publishes_only_the_identifier_envelope_after_commit() -> None:
    user, organization = _authorized_context()
    token = uuid4()
    with patch("hipercare.jobs.services.celery_app.signature") as signature:
        job, created = create_document_processing_job(
            user=user,
            organization=organization,
            idempotency_key=f"synthetic-job-{token}",
            input_reference=f"urn:hipercare:synthetic-document:{token}",
        )
    assert created
    signature.assert_called_once_with(
        "hipercare.documents.extract_text.v1",
        kwargs={
            "job_id": str(job.id),
            "tenant_id": str(organization.id),
            "correlation_id": str(job.correlation_id),
        },
    )
    signature.return_value.apply_async.assert_called_once_with(
        task_id=str(job.dispatch_id),
        queue="documents",
        routing_key="documents",
    )
    assert job.input_reference not in str(signature.call_args)

    with patch("hipercare.jobs.services.celery_app.signature") as repeated_signature:
        repeated, created = create_document_processing_job(
            user=user,
            organization=organization,
            idempotency_key=f"synthetic-job-{token}",
            input_reference=f"urn:hipercare:synthetic-document:{token}",
        )
    assert not created
    assert repeated.id == job.id
    repeated_signature.assert_not_called()


def test_document_task_is_tenant_bound_idempotent_and_review_gated() -> None:
    user, organization = _authorized_context()
    job = _create_job(user, organization)
    envelope = {
        "job_id": str(job.id),
        "tenant_id": str(organization.id),
        "correlation_id": str(job.correlation_id),
    }
    extract_document_text.apply(kwargs=envelope, task_id=str(job.dispatch_id)).get()
    job.refresh_from_db()
    assert job.state == AsyncJob.State.NEEDS_REVIEW
    assert job.progress == 100
    assert job.review_state == AsyncJob.ReviewState.PENDING
    assert job.output_reference == f"urn:hipercare:synthetic-document-result:{job.id}"
    assert job.attempt_count == 1

    extract_document_text.apply(kwargs=envelope, task_id=str(job.dispatch_id)).get()
    job.refresh_from_db()
    assert job.attempt_count == 1

    other_user, other_organization = _authorized_context("other-job-clinic")
    other_job = _create_job(other_user, other_organization)
    extract_document_text.apply(
        kwargs={
            "job_id": str(other_job.id),
            "tenant_id": str(organization.id),
            "correlation_id": str(other_job.correlation_id),
        },
        task_id=str(other_job.dispatch_id),
    ).get()
    other_job.refresh_from_db()
    assert other_job.state == AsyncJob.State.QUEUED


def test_api_hides_job_objects_across_tenants_and_excludes_input_references() -> None:
    user, organization = _authorized_context()
    other_user, other_organization = _authorized_context("api-other-job-clinic")
    client = APIClient()
    client.force_authenticate(user=user)
    token = uuid4()
    with patch("hipercare.jobs.services._publish_async_job"):
        response = client.post(
            reverse("document-processing-job-create"),
            {
                "organization_id": str(organization.id),
                "idempotency_key": f"api-synthetic-{token}",
                "input_reference": f"urn:hipercare:synthetic-document:{token}",
            },
            format="json",
        )
    assert response.status_code == 202
    assert response.headers["Location"] == response.data["status_url"]
    assert "input_reference" not in response.data
    assert "idempotency_key" not in response.data
    assert "dispatch_id" not in response.data

    other_job = _create_job(other_user, other_organization)
    response = client.get(reverse("async-job-detail", kwargs={"job_id": other_job.id}))
    assert response.status_code == 404


def test_cancel_and_retry_are_cooperative_bounded_transitions() -> None:
    user, organization = _authorized_context()
    job = _create_job(user, organization)
    cancelled = request_job_cancellation(user=user, job_id=job.id)
    assert cancelled.state == AsyncJob.State.CANCELLED

    failed = _create_job(user, organization)
    mark_job_failed(
        job_id=failed.id,
        tenant_id=organization.id,
        dispatch_id=failed.dispatch_id,
        classification=AsyncJob.ErrorClassification.TRANSIENT,
        error_code="synthetic_transient_failure",
        source="test",
    )
    previous_dispatch_id = failed.dispatch_id
    client = APIClient()
    client.force_authenticate(user=user)
    with patch("hipercare.jobs.services._publish_async_job"):
        response = client.post(reverse("async-job-retry", kwargs={"job_id": failed.id}))
    assert response.status_code == 202
    failed.refresh_from_db()
    assert failed.state == AsyncJob.State.QUEUED
    assert failed.manual_retry_count == 1
    assert failed.dispatch_id != previous_dispatch_id


def test_job_rejects_non_opaque_references_and_missing_capability() -> None:
    user, organization = _authorized_context()
    with pytest.raises(ValidationError, match="opaque HiPerCare"):
        AsyncJob(
            organization=organization,
            requested_by=user,
            job_type=AsyncJob.Type.DOCUMENT_TEXT_EXTRACTION_V1,
            idempotency_key="synthetic-invalid-reference",
            input_reference="https://example.invalid/patient/Synthetic-Name",
        ).full_clean()

    DeploymentConfiguration.objects.filter(organization=organization).update(
        enabled_capabilities=[Capability.CLINICAL_DOCUMENTS]
    )
    client = APIClient()
    client.force_authenticate(user=user)
    token = uuid4()
    response = client.post(
        reverse("document-processing-job-create"),
        {
            "organization_id": str(organization.id),
            "idempotency_key": f"unauthorized-{token}",
            "input_reference": f"urn:hipercare:synthetic-document:{token}",
        },
        format="json",
    )
    assert response.status_code == 403


def test_publish_failure_remains_durable_and_sanitized_for_reconciliation() -> None:
    user, organization = _authorized_context()
    token = uuid4()
    with patch("hipercare.jobs.services.celery_app.signature") as signature:
        signature.return_value.apply_async.side_effect = RuntimeError(
            "secret-bearing broker detail that must not persist"
        )
        job, _ = create_document_processing_job(
            user=user,
            organization=organization,
            idempotency_key=f"publish-failure-{token}",
            input_reference=f"urn:hipercare:synthetic-document:{token}",
        )
    job.refresh_from_db()
    assert job.state == AsyncJob.State.QUEUED
    delivery = JobDelivery.objects.get(job=job)
    assert delivery.last_error == "broker_publish_failed"
    assert "secret" not in delivery.last_error


def test_task_retry_is_bounded_and_persists_only_safe_failure_codes() -> None:
    user, organization = _authorized_context()
    job = _create_job(user, organization)
    envelope = {
        "job_id": str(job.id),
        "tenant_id": str(organization.id),
        "correlation_id": str(job.correlation_id),
    }
    with (
        patch(
            "hipercare.documents.tasks.process_synthetic_document",
            side_effect=TransientDocumentProcessingError("synthetic_safe_retry"),
        ),
        pytest.raises(Retry),
    ):
        extract_document_text.apply(
            kwargs=envelope,
            task_id=str(job.dispatch_id),
            throw=True,
        )
    job.refresh_from_db()
    assert job.state == AsyncJob.State.QUEUED
    assert job.error_classification == AsyncJob.ErrorClassification.TRANSIENT
    assert job.error_code == "document_processing_retry"

    with patch(
        "hipercare.documents.tasks.process_synthetic_document",
        side_effect=TransientDocumentProcessingError("synthetic_safe_retry"),
    ):
        extract_document_text.apply(
            kwargs=envelope,
            task_id=str(job.dispatch_id),
            retries=3,
        )
    job.refresh_from_db()
    assert job.state == AsyncJob.State.FAILED
    assert job.error_code == "document_processing_retries_exhausted"


def test_escaped_worker_failure_is_sanitized_by_the_task_base() -> None:
    user, organization = _authorized_context()
    job = _create_job(user, organization)
    envelope = {
        "job_id": str(job.id),
        "tenant_id": str(organization.id),
        "correlation_id": str(job.correlation_id),
    }
    extract_document_text.on_failure(
        RuntimeError("secret-bearing worker failure"),
        str(job.dispatch_id),
        (),
        envelope,
        None,
    )
    job.refresh_from_db()
    assert job.state == AsyncJob.State.FAILED
    assert job.error_classification == AsyncJob.ErrorClassification.TRANSIENT
    assert job.error_code == "task_execution_failed"
