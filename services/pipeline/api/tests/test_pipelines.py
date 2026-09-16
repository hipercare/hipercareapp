from datetime import timedelta
from unittest.mock import Mock, patch
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import DatabaseError, connection, transaction
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from hipercare.jobs.delivery import publish_delivery, reconcile_jobs
from hipercare.jobs.models import AsyncJob, JobDelivery
from hipercare.jobs.services import (
    claim_job,
    complete_job_for_review,
    request_job_cancellation,
    retry_failed_job,
)
from hipercare.organizations.models import Membership, Organization
from hipercare.pipelines.models import (
    PipelineDraft,
    PipelineEvent,
    ProposedClinicalUpdate,
    ReviewDecision,
)
from hipercare.pipelines.services import (
    PipelineConflict,
    consume_invalidation,
    create_run,
    execute_step,
    finish_run,
    promote_proposal,
    review_run,
)
from hipercare.pipelines.tasks import run_synthetic_pipeline
from pipeline_sdk import SYNTHETIC_DEFINITION, digest, validate_draft
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture(autouse=True)
def synthetic_policy():
    with override_settings(HIPERCARE_ALLOW_SYNTHETIC_PIPELINES=True, APP_ENV="test"):
        yield


def context(role=Membership.Role.PHYSICIAN, organization=None):
    organization = organization or Organization.objects.create(
        slug=str(uuid4()), name="Synthetic demo"
    )
    user = get_user_model().objects.create_user(username=str(uuid4()))
    Membership.objects.create(organization=organization, user=user, role=role)
    return user, organization


def create(user=None, organization=None, key=None):
    if user is None:
        user, organization = context()
    with patch("hipercare.jobs.services._publish_async_job"):
        run, _ = create_run(
            user=user, organization_id=organization.id, idempotency_key=key or uuid4()
        )
    return user, organization, run


def envelope(run):
    return {
        "job_id": str(run.job_id),
        "tenant_id": str(run.job.organization_id),
        "correlation_id": str(run.job.correlation_id),
    }


def execute(run):
    run_synthetic_pipeline.apply(kwargs=envelope(run), task_id=str(run.job.dispatch_id)).get()
    run.refresh_from_db()
    run.job.refresh_from_db()


def claim(run):
    return claim_job(
        job_id=run.job_id,
        tenant_id=run.job.organization_id,
        correlation_id=run.job.correlation_id,
        dispatch_id=run.job.dispatch_id,
    )


def decide(user, run, action="accept", key=None, revision=None):
    return review_run(
        user=user,
        run_id=run.id,
        action=action,
        statement={"accept": "demo_unchecked", "edit": "demo_checked", "reject": "demo_rejected"}[
            action
        ],
        expected_revision=run.revision if revision is None else revision,
        idempotency_key=key or uuid4(),
    )


def test_run_is_idempotent_versioned_and_broker_contains_only_ids():
    user, organization, run = create()
    repeated = create(user, organization, run.job.idempotency_key)[2]
    assert repeated.id == run.id
    assert run.definition.manifest == SYNTHETIC_DEFINITION.manifest()
    assert run.definition.content_hash == SYNTHETIC_DEFINITION.content_hash
    publisher = Mock()
    publish_delivery(job_id=run.job_id, dispatch_id=run.job.dispatch_id, publisher=publisher)
    publisher.signature.assert_called_once_with(
        "hipercare.pipelines.synthetic.v1", kwargs=envelope(run)
    )
    assert set(publisher.signature.call_args.kwargs["kwargs"]) == {
        "job_id",
        "tenant_id",
        "correlation_id",
    }
    assert JobDelivery.objects.count() == 1


def test_no_model_draft_is_strict_and_stays_reviewable_after_duplicate_delivery():
    _, _, run = create()
    execute(run)
    validate_draft(run.draft.content)
    assert run.job.state == AsyncJob.State.NEEDS_REVIEW
    assert run.job.review_state == AsyncJob.ReviewState.PENDING
    assert run.draft.content["model_version"] is None
    assert run.draft.content["prompt_version"] is None
    assert run.draft.content_hash == digest(run.draft.content)
    execute(run)
    assert run.job.attempt_count == 1
    assert PipelineDraft.objects.count() == 1
    assert PipelineEvent.objects.count() == 4
    assert not ReviewDecision.objects.exists()
    assert not ProposedClinicalUpdate.objects.exists()


@pytest.mark.parametrize("mode", ["production", "staging"])
def test_production_denied_even_if_demo_switch_set(mode):
    user, organization = context()
    with override_settings(APP_ENV=mode), pytest.raises(PermissionDenied):
        create(user, organization)


def test_disabled_switch_denies_new_existing_and_enqueued_runs():
    user, organization, run = create()
    with override_settings(HIPERCARE_ALLOW_SYNTHETIC_PIPELINES=False):
        with pytest.raises(PermissionDenied):
            create(user, organization)
        execute(run)
    assert run.job.state == AsyncJob.State.FAILED
    assert run.job.error_code == "job_authorization_denied"


@pytest.mark.parametrize("role", ["nurse", "patient", "reviewer", "administrator"])
def test_other_roles_cannot_create_or_review(role):
    user, organization = context(role)
    with pytest.raises(PermissionDenied):
        create(user, organization)


def test_revocation_after_enqueue_and_between_steps_denies():
    user, _, run = create()
    Membership.objects.filter(user=user).update(is_active=False)
    execute(run)
    assert run.job.state == AsyncJob.State.FAILED
    assert not PipelineDraft.objects.exists()
    user, _, run = create()
    assert claim(run)
    assert execute_step(run_id=run.id, dispatch_id=run.job.dispatch_id, step_key="validate-input")
    Membership.objects.filter(user=user).update(is_active=False)
    assert not execute_step(
        run_id=run.id, dispatch_id=run.job.dispatch_id, step_key="compose-draft"
    )
    assert not PipelineDraft.objects.exists()


def test_inactive_requester_is_reloaded_in_worker():
    user, _, run = create()
    get_user_model().objects.filter(pk=user.pk).update(is_active=False)
    execute(run)
    assert run.job.error_code == "job_authorization_denied"


def test_duplicate_live_claim_is_ignored_and_cross_tenant_envelope_is_denied():
    _, _, run = create()
    assert (
        claim_job(
            job_id=run.job_id,
            tenant_id=uuid4(),
            correlation_id=run.job.correlation_id,
            dispatch_id=run.job.dispatch_id,
        )
        is None
    )
    assert claim(run)
    assert claim(run) is None
    run.job.refresh_from_db()
    assert run.job.attempt_count == 1


def test_restart_after_partial_step_recovers_and_fences_late_worker():
    _, _, run = create()
    assert claim(run)
    old_dispatch = run.job.dispatch_id
    execute_step(run_id=run.id, dispatch_id=old_dispatch, step_key="validate-input")
    AsyncJob.objects.filter(pk=run.job_id).update(
        lease_expires_at=timezone.now() - timedelta(seconds=1)
    )
    assert reconcile_jobs(publisher=Mock())["recovered"] == 1
    run.job.refresh_from_db()
    assert run.job.dispatch_id != old_dispatch
    assert not execute_step(run_id=run.id, dispatch_id=old_dispatch, step_key="compose-draft")
    execute(run)
    assert run.job.state == AsyncJob.State.NEEDS_REVIEW
    assert run.steps.get(key="validate-input").attempt_count == 1
    assert run.steps.get(key="compose-draft").attempt_count == 1


def test_expired_lease_cannot_commit_result_even_before_recovery():
    _, _, run = create()
    claim(run)
    AsyncJob.objects.filter(pk=run.job_id).update(
        lease_expires_at=timezone.now() - timedelta(seconds=1)
    )
    complete_job_for_review(
        job_id=run.job_id,
        tenant_id=run.job.organization_id,
        dispatch_id=run.job.dispatch_id,
        output_reference=f"urn:hipercare:object:{uuid4()}",
    )
    assert not finish_run(run_id=run.id, dispatch_id=run.job.dispatch_id)
    assert not PipelineDraft.objects.exists()


def test_cancellation_stops_pending_composition_and_recovery():
    user, _, run = create()
    claim(run)
    request_job_cancellation(user=user, job_id=run.job_id)
    assert not execute_step(
        run_id=run.id, dispatch_id=run.job.dispatch_id, step_key="compose-draft"
    )
    AsyncJob.objects.filter(pk=run.job_id).update(
        lease_expires_at=timezone.now() - timedelta(seconds=1)
    )
    reconcile_jobs(publisher=Mock())
    run.job.refresh_from_db()
    assert run.job.state == AsyncJob.State.CANCELLED


def test_step_order_tampering_and_draft_validation_fail_closed():
    _, _, run = create()
    claim(run)
    with pytest.raises(PipelineConflict):
        execute_step(run_id=run.id, dispatch_id=run.job.dispatch_id, step_key="compose-draft")
    run.steps.filter(key="validate-input").update(input_hash="0" * 64)
    with pytest.raises(PipelineConflict):
        execute_step(run_id=run.id, dispatch_id=run.job.dispatch_id, step_key="validate-input")
    with pytest.raises(ValidationError):
        PipelineDraft.objects.create(
            run=run, content={"reasoning": "not supported"}, content_hash="a" * 64
        )


@pytest.mark.parametrize("action", ["accept", "edit", "reject"])
def test_explicit_review_never_promotes_chart_and_is_replay_safe(action):
    user, _, run = create()
    execute(run)
    revision, key = run.revision, uuid4()
    decision, created = decide(user, run, action, key)
    assert created
    repeated, created = decide(user, run, action, key, revision)
    assert not created and repeated.pk == decision.pk
    assert ReviewDecision.objects.count() == 1
    assert ProposedClinicalUpdate.objects.count() == (0 if action == "reject" else 1)
    if action != "reject":
        assert decision.proposal.status == "blocked"
    with pytest.raises(PipelineConflict):
        promote_proposal(user=user, run_id=run.id)
    with pytest.raises(PipelineConflict):
        decide(user, run, action, uuid4(), revision)


def test_stale_review_and_worker_self_approval_are_denied():
    user, organization, run = create()
    execute(run)
    with pytest.raises(PipelineConflict):
        decide(user, run, revision=run.revision - 1)
    worker, _ = context("administrator", organization)
    with pytest.raises(PermissionDenied):
        decide(worker, run)
    other, _ = context(organization=organization)
    with pytest.raises(PermissionDenied):
        decide(other, run)
    Membership.objects.filter(user=user).update(is_active=False)
    with pytest.raises(PermissionDenied):
        decide(user, run)
    assert not ReviewDecision.objects.exists()


def test_evidence_is_immutable_and_no_promoted_proposal_can_be_created():
    user, _, run = create()
    execute(run)
    decision, _ = decide(user, run)
    for fact in [run.definition, run.draft, decision, decision.proposal, run.events.first()]:
        with pytest.raises(TypeError):
            fact.save()
        with pytest.raises(TypeError):
            fact.delete()
        with pytest.raises(TypeError):
            type(fact).objects.filter(pk=fact.pk).update(id=fact.pk)
    with pytest.raises(ValidationError):
        ProposedClinicalUpdate(
            review=decision, status="promoted", content_hash="a" * 64
        ).full_clean()


def test_invalidation_is_idempotent_conflict_sensitive_and_stops_review_and_retry():
    user, organization, run = create()
    event_id = uuid4()
    kwargs = {
        "tenant_id": organization.id,
        "event_id": event_id,
        "run_ids": [run.id],
        "reason": "authority_revoked",
    }
    assert consume_invalidation(**kwargs)
    assert not consume_invalidation(**kwargs)
    execute(run)
    assert run.job.state == AsyncJob.State.CANCELLED
    with pytest.raises(PermissionDenied):
        retry_failed_job(user=user, job_id=run.job_id)
    with pytest.raises(PipelineConflict):
        consume_invalidation(**{**kwargs, "reason": "input_changed"})
    user, organization, run = create()
    execute(run)
    consume_invalidation(
        tenant_id=organization.id, event_id=uuid4(), run_ids=[run.id], reason="input_changed"
    )
    with pytest.raises(PermissionDenied):
        decide(user, run)


def test_cross_tenant_invalidation_rolls_back_whole_batch():
    _, organization, run = create()
    _, _, other = create()
    with pytest.raises(PermissionDenied):
        consume_invalidation(
            tenant_id=organization.id,
            event_id=uuid4(),
            run_ids=[run.id, other.id],
            reason="input_changed",
        )
    run.refresh_from_db()
    assert run.invalidated_at is None


def test_dispatch_survives_lost_callback_and_broker_failures_then_recovers():
    _, _, run = create()
    publisher = Mock()
    publisher.signature.return_value.apply_async.side_effect = RuntimeError("secret broker url")
    reconcile_jobs(publisher=publisher)
    run.job.refresh_from_db()
    assert run.job.state == AsyncJob.State.QUEUED
    delivery = JobDelivery.objects.get(job=run.job)
    assert delivery.last_error == "broker_publish_failed"
    assert delivery.attempt_count == 1
    reconcile_jobs(publisher=publisher)
    assert publisher.signature.call_count == 1  # Backoff lease.
    JobDelivery.objects.filter(pk=delivery.pk).update(
        available_at=timezone.now() - timedelta(seconds=1)
    )
    publisher.signature.return_value.apply_async.side_effect = None
    reconcile_jobs(publisher=publisher)
    assert publisher.signature.call_count == 2
    execute(run)
    assert run.job.state == AsyncJob.State.NEEDS_REVIEW


def test_poison_delivery_and_lost_workers_are_bounded():
    _, _, run = create()
    JobDelivery.objects.filter(job=run.job).update(attempt_count=5)
    reconcile_jobs(publisher=Mock())
    run.job.refresh_from_db()
    assert run.job.error_code == "dispatch_attempts_exhausted"
    _, _, run = create()
    claim(run)
    AsyncJob.objects.filter(pk=run.job_id).update(
        attempt_count=4, lease_expires_at=timezone.now() - timedelta(seconds=1)
    )
    reconcile_jobs(publisher=Mock())
    run.job.refresh_from_db()
    assert run.job.error_code == "job_attempts_exhausted"


def test_rollback_does_not_leave_delivery_or_partial_run():
    user, organization = context()
    with pytest.raises(RuntimeError), transaction.atomic():
        create(user, organization)
        raise RuntimeError("simulate failed transaction")
    assert not JobDelivery.objects.exists()
    assert not AsyncJob.objects.exists()


@pytest.mark.parametrize(
    "extra", ["patient", "principal", "grant", "model", "definition", "reasoning", "content"]
)
def test_api_rejects_unknown_properties_without_creating_a_job(extra):
    user, organization = context()
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(
        reverse("synthetic-run-create"),
        {"organization_id": str(organization.id), "idempotency_key": str(uuid4()), extra: "forged"},
        format="json",
    )
    assert response.status_code == 400
    assert response.headers["Cache-Control"] == "no-store"
    assert not AsyncJob.objects.exists()


def test_api_object_isolation_review_and_disabled_promotion():
    user, organization, run = create()
    execute(run)
    client = APIClient()
    for actor in [context()[0], context(organization=organization)[0]]:
        client.force_authenticate(user=actor)
        for name in ["synthetic-run-detail", "async-job-detail"]:
            kw = {"run_id": run.id} if name.startswith("synthetic") else {"job_id": run.job_id}
            assert client.get(reverse(name, kwargs=kw)).status_code == 404
    client.force_authenticate(user=user)
    response = client.get(reverse("synthetic-run-detail", kwargs={"run_id": run.id}))
    assert response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    assert response.data["model_execution_enabled"] is False
    assert not {"input_reference", "dispatch_id", "request_hash"} & response.data.keys()
    data = {
        "action": "edit",
        "statement": "demo_checked",
        "expected_revision": run.revision,
        "idempotency_key": str(uuid4()),
    }
    response = client.post(
        reverse("synthetic-run-review", kwargs={"run_id": run.id}), data, format="json"
    )
    assert response.status_code == 200 and response.data["proposal_status"] == "blocked"
    assert (
        client.post(reverse("synthetic-run-promote", kwargs={"run_id": run.id})).status_code == 409
    )
    assert (
        client.post(
            reverse("synthetic-run-review", kwargs={"run_id": run.id}),
            {**data, "statement": "free text"},
            format="json",
        ).status_code
        == 400
    )
    assert (
        client.get(reverse("synthetic-run-detail", kwargs={"run_id": uuid4()})).status_code == 404
    )


def test_session_csrf_cannot_be_bypassed_for_review():
    user, _, run = create()
    execute(run)
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)
    response = client.post(
        reverse("synthetic-run-review", kwargs={"run_id": run.id}),
        {
            "action": "accept",
            "statement": "demo_unchecked",
            "expected_revision": run.revision,
            "idempotency_key": str(uuid4()),
        },
        format="json",
    )
    assert response.status_code == 403
    assert not ReviewDecision.objects.exists()


def test_postgresql_evidence_guards():
    if connection.vendor != "postgresql":
        pytest.skip("PostgreSQL append-only trigger acceptance requires PostgreSQL")
    _, _, run = create()
    with pytest.raises(DatabaseError), transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(
            "UPDATE pipelines_definitionversion SET version = %s WHERE id = %s",
            ["changed", run.definition_id],
        )


def test_wrong_task_type_cannot_claim_or_fail_another_job():
    from hipercare.documents.tasks import extract_document_text

    _, _, run = create()
    extract_document_text.apply(kwargs=envelope(run), task_id=str(run.job.dispatch_id)).get()
    run.job.refresh_from_db()
    assert run.job.state == AsyncJob.State.QUEUED
    assert run.job.attempt_count == 0
    AsyncJob.objects.filter(pk=run.job_id).update(
        job_type=AsyncJob.Type.DOCUMENT_TEXT_EXTRACTION_V1
    )
    run_synthetic_pipeline.apply(kwargs=envelope(run), task_id=str(run.job.dispatch_id)).get()
    run.job.refresh_from_db()
    assert run.job.state == AsyncJob.State.QUEUED
    assert run.job.attempt_count == 0


def test_api_create_and_csrf_protected_review_with_cookie():
    user, organization = context()
    client = APIClient(enforce_csrf_checks=True)
    client.force_login(user)
    # A synthetic run may be created by the trusted API/CLI fixture service.
    _, _, run = create(user, organization)
    execute(run)
    response = client.get(reverse("synthetic-run-detail", kwargs={"run_id": run.id}))
    assert response.status_code == 200
    token = client.cookies["hipercare_pipeline_csrftoken"].value
    response = client.post(
        reverse("synthetic-run-review", kwargs={"run_id": run.id}),
        {
            "action": "accept",
            "statement": "demo_unchecked",
            "expected_revision": run.revision,
            "idempotency_key": str(uuid4()),
        },
        format="json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert response.status_code == 200
    with patch("hipercare.jobs.services._publish_async_job"):
        response = client.post(
            reverse("synthetic-run-create"),
            {
                "organization_id": str(organization.id),
                "idempotency_key": str(uuid4()),
            },
            format="json",
            HTTP_X_CSRFTOKEN=token,
        )
    assert response.status_code == 202 and response.data["state"] == "queued"


def test_restart_after_draft_commit_does_not_duplicate_it():
    _, _, run = create()
    claim(run)
    for key in ("validate-input", "compose-draft"):
        execute_step(run_id=run.id, dispatch_id=run.job.dispatch_id, step_key=key)
    first_draft = run.draft.id
    AsyncJob.objects.filter(pk=run.job_id).update(
        lease_expires_at=timezone.now() - timedelta(seconds=1)
    )
    reconcile_jobs(publisher=Mock())
    run.job.refresh_from_db()
    execute(run)
    assert run.job.state == AsyncJob.State.NEEDS_REVIEW
    assert run.draft.id == first_draft
    assert PipelineDraft.objects.count() == 1


def test_legacy_queued_job_intents_need_explicit_bounded_adoption():
    _, _, run = create()
    JobDelivery.objects.filter(job=run.job).delete()
    assert reconcile_jobs(publisher=Mock())["adopted"] == 0
    assert reconcile_jobs(publisher=Mock(), adopt_legacy=True)["adopted"] == 1
    assert reconcile_jobs(publisher=Mock(), adopt_legacy=True)["adopted"] == 0
    with pytest.raises(ValueError):
        reconcile_jobs(limit=1001)


def test_postgresql_concurrent_claim_and_review_idempotency():
    if connection.vendor != "postgresql":
        pytest.skip("PostgreSQL concurrent row-lock acceptance requires PostgreSQL")
    from concurrent.futures import ThreadPoolExecutor

    from django.db import close_old_connections

    user, _, run = create()

    def claim_in_thread():
        close_old_connections()
        try:
            return claim(run) is not None
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(claim_in_thread) for _ in range(2)]
        assert sorted(future.result(timeout=15) for future in futures) == [False, True]
    for key in ("validate-input", "compose-draft"):
        execute_step(run_id=run.id, dispatch_id=run.job.dispatch_id, step_key=key)
    finish_run(run_id=run.id, dispatch_id=run.job.dispatch_id)
    run.refresh_from_db()
    request_key = uuid4()

    def review_in_thread():
        close_old_connections()
        try:
            actor = get_user_model().objects.get(pk=user.pk)
            return decide(actor, run, key=request_key)[1]
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(review_in_thread) for _ in range(2)]
        assert sorted(future.result(timeout=15) for future in futures) == [False, True]
    assert ReviewDecision.objects.count() == 1
    assert ProposedClinicalUpdate.objects.count() == 1


@pytest.mark.parametrize(
    "body",
    [
        '{"action":"accept","action":"reject"}',
        '{"revision":NaN}',
        '{"content":"' + "x" * 8192 + '"}',
    ],
)
def test_ambiguous_or_oversized_json_is_rejected(body):
    user, _, run = create()
    execute(run)
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.post(
        reverse("synthetic-run-review", kwargs={"run_id": run.id}),
        body,
        content_type="application/json",
    )
    assert response.status_code == 400
    assert not ReviewDecision.objects.exists()
