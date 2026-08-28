from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from hipercare.ai_assistance.models import AIRecommendation
from hipercare.audit.models import AuditEvent
from hipercare.capabilities.models import (
    Capability,
    CareSettingProfile,
    DeploymentConfiguration,
    DeploymentMode,
)
from hipercare.capabilities.services import effective_capabilities, usable_configuration
from hipercare.clinical_repositories.adapters import (
    NativeClinicalRepository,
    SyntheticFHIRRepository,
)
from hipercare.clinical_repositories.contracts import (
    ClinicalContextRequest,
    RepositoryNotConfigured,
    RepositoryOperation,
    RepositoryResourceNotFound,
    UnsupportedRepository,
)
from hipercare.clinical_repositories.registry import repository_for_configuration
from hipercare.integrations.models import OutboxEvent, WorkflowJob
from hipercare.integrations.services import add_outbox_event
from hipercare.jobs.models import AsyncJob
from hipercare.organizations.models import Department, Facility, Membership, Organization
from hipercare.organizations.services import ensure_implicit_care_structure
from hipercare.patients.models import Patient
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_health_is_public_but_current_user_is_not() -> None:
    client = APIClient()
    assert client.get("/api/v1/health/").json() == {
        "service": "core-api",
        "status": "ok",
        "version": "v1",
    }
    assert client.get("/api/v1/me/").status_code in {401, 403}


def test_current_user_returns_only_active_membership_context() -> None:
    user = get_user_model().objects.create_user(
        username="clinician", email="synthetic@example.invalid"
    )
    organization = Organization.objects.create(slug="example-clinic", name="Example Clinic")
    Membership.objects.create(
        user=user,
        organization=organization,
        role=Membership.Role.PHYSICIAN,
    )
    client = APIClient()
    client.force_login(user)
    response = client.get("/api/v1/me/")
    assert response.status_code == 200
    assert response.json()["memberships"] == [
        {
            "organization_id": str(organization.id),
            "organization_name": "Example Clinic",
            "role": "physician",
            "deployment_configured": False,
            "deployment_mode": None,
            "care_setting_profile": None,
            "repository_key": None,
            "jurisdiction_code": None,
            "country_pack_version": None,
            "configuration_version": None,
            "capabilities": [],
        }
    ]


def test_capabilities_require_active_configuration_and_role_permission() -> None:
    user = get_user_model().objects.create_user(username="nurse")
    organization = Organization.objects.create(slug="capability-clinic", name="Capability Clinic")
    membership = Membership.objects.create(
        user=user,
        organization=organization,
        role=Membership.Role.NURSE,
    )
    configuration = DeploymentConfiguration.objects.create(
        organization=organization,
        mode=DeploymentMode.NATIVE,
        profile=CareSettingProfile.CLINIC,
        repository_key="native",
        jurisdiction_code="us",
        country_pack_version="foundation-1",
        enabled_capabilities=[
            Capability.PATIENTS_READ,
            Capability.ENCOUNTERS_OUTPATIENT,
            Capability.AI_DOCUMENTATION,
        ],
        is_active=True,
    )
    assert effective_capabilities(membership, configuration) == (
        "encounters.outpatient",
        "patients.read",
    )

    client = APIClient()
    client.force_login(user)
    context = client.get("/api/v1/me/").json()["memberships"][0]
    assert context["deployment_mode"] == "native"
    assert context["care_setting_profile"] == "clinic"
    assert context["repository_key"] == "native"
    assert context["jurisdiction_code"] == "us"
    assert context["country_pack_version"] == "foundation-1"
    assert context["configuration_version"] == 1
    assert context["capabilities"] == ["encounters.outpatient", "patients.read"]


def test_deployment_configuration_fails_closed_for_invalid_mode_and_future_hospital() -> None:
    organization = Organization.objects.create(slug="invalid-deployment", name="Invalid")
    with pytest.raises(ValidationError, match="Native mode requires"):
        DeploymentConfiguration(
            organization=organization,
            mode=DeploymentMode.NATIVE,
            profile=CareSettingProfile.SOLO,
            repository_key="external-ehr",
        ).full_clean()

    with pytest.raises(ValidationError, match="cannot be activated"):
        DeploymentConfiguration(
            organization=organization,
            mode=DeploymentMode.NATIVE,
            profile=CareSettingProfile.HOSPITAL_NATIVE,
            repository_key="native",
            jurisdiction_code="us",
            country_pack_version="foundation-1",
            is_active=True,
        ).full_clean()


def test_organization_hierarchy_rejects_cross_tenant_links() -> None:
    organization = Organization.objects.create(slug="hierarchy-one", name="Hierarchy One")
    other = Organization.objects.create(slug="hierarchy-two", name="Hierarchy Two")
    facility = Facility.objects.create(organization=organization, code="main", name="Main")
    other_facility = Facility.objects.create(organization=other, code="main", name="Other")
    Department.objects.create(
        organization=organization,
        facility=facility,
        code="outpatient",
        name="Outpatient",
    )
    with pytest.raises(ValidationError, match="organizations must match"):
        Department.objects.create(
            organization=organization,
            facility=other_facility,
            code="cross-tenant",
            name="Invalid",
        )


def test_solo_practice_can_hide_an_idempotent_implicit_hierarchy() -> None:
    organization = Organization.objects.create(slug="solo-implicit", name="Solo")
    first = ensure_implicit_care_structure(organization)
    second = ensure_implicit_care_structure(organization)
    assert first.facility.id == second.facility.id
    assert first.department.id == second.department.id
    assert first.location.id == second.location.id
    assert first.facility.is_implicit is True
    assert first.location.department_id == first.department.id


def test_native_and_synthetic_fhir_adapters_share_foundation_contract() -> None:
    organization = Organization.objects.create(slug="repository-test", name="Repository Test")
    patient = Patient.objects.create(organization=organization)
    request = ClinicalContextRequest(
        organization_id=organization.id,
        patient_id=patient.id,
        purpose_of_use="synthetic-contract-test",
    )
    repositories = [
        NativeClinicalRepository(),
        SyntheticFHIRRepository(
            {
                patient.id: {
                    "resourceType": "Patient",
                    "id": str(patient.id),
                    "meta": {"versionId": "synthetic-fhir-r4-v1"},
                    "managingOrganization": {"reference": f"Organization/{organization.id}"},
                }
            }
        ),
    ]

    for repository in repositories:
        assert repository.operations == {
            RepositoryOperation.RESOLVE_CONTEXT,
            RepositoryOperation.READ_SNAPSHOT_MANIFEST,
        }
        context = repository.resolve_context(request)
        manifest = repository.build_snapshot_manifest(context)
        assert manifest.schema_version == "1.0.0"
        assert manifest.patient_id == patient.id
        assert manifest.resource_references == (f"Patient/{patient.id}",)

    other_organization = Organization.objects.create(slug="repository-other", name="Other")
    with pytest.raises(RepositoryResourceNotFound, match="Clinical context was not found"):
        repositories[1].resolve_context(
            ClinicalContextRequest(
                organization_id=other_organization.id,
                patient_id=patient.id,
                purpose_of_use="synthetic-contract-test",
            )
        )


def test_repository_registry_fails_closed() -> None:
    organization = Organization.objects.create(slug="registry-test", name="Registry Test")
    with pytest.raises(RepositoryNotConfigured):
        repository_for_configuration(None)

    configuration = DeploymentConfiguration.objects.create(
        organization=organization,
        mode=DeploymentMode.CONNECTED,
        profile=CareSettingProfile.CLINIC,
        repository_key="unimplemented-ehr",
        jurisdiction_code="bo",
        country_pack_version="foundation-1",
        is_active=True,
    )
    with pytest.raises(UnsupportedRepository):
        repository_for_configuration(configuration)
    assert usable_configuration(configuration) is None


def test_audit_events_are_append_only() -> None:
    event = AuditEvent.objects.create(
        action="patient.read",
        resource_type="patient",
        resource_id=uuid4(),
        outcome="allowed",
        correlation_id=uuid4(),
    )
    event.outcome = "changed"
    with pytest.raises(TypeError, match="append-only"):
        event.save()
    with pytest.raises(TypeError, match="append-only"):
        AuditEvent.objects.filter(pk=event.pk).delete()

    with pytest.raises(ValidationError, match="Unsupported audit metadata"):
        AuditEvent.objects.create(
            action="patient.read",
            resource_type="patient",
            outcome="allowed",
            correlation_id=uuid4(),
            metadata={"patient_name": "Synthetic Patient"},
        )


@pytest.mark.django_db(transaction=True)
def test_outbox_requires_the_domain_transaction() -> None:
    aggregate_id = uuid4()
    with pytest.raises(RuntimeError, match=r"transaction\.atomic"):
        add_outbox_event(
            aggregate_type="patient",
            aggregate_id=aggregate_id,
            event_type="hipercare.patient.created.v1",
            payload={"patient_id": str(aggregate_id)},
        )
    with transaction.atomic():
        add_outbox_event(
            aggregate_type="patient",
            aggregate_id=aggregate_id,
            event_type="hipercare.patient.created.v1",
            payload={"patient_id": str(aggregate_id)},
        )
    assert OutboxEvent.objects.get().aggregate_id == aggregate_id

    with transaction.atomic(), pytest.raises(ValidationError, match="unsupported keys"):
        add_outbox_event(
            aggregate_type="patient",
            aggregate_id=aggregate_id,
            event_type="hipercare.patient.updated.v1",
            payload={"clinical_note": "Synthetic content that must not enter the outbox"},
        )


def test_ai_draft_cannot_cross_organization_boundaries_or_self_approve() -> None:
    organization = Organization.objects.create(slug="one", name="One")
    other_organization = Organization.objects.create(slug="two", name="Two")
    patient = Patient.objects.create(organization=organization)
    requested_by = get_user_model().objects.create_user(username="ai-job-requester")
    job = AsyncJob.objects.create(
        organization=other_organization,
        requested_by=requested_by,
        job_type=AsyncJob.Type.AI_DRAFT_DOCUMENTATION_V1,
        idempotency_key="synthetic-1",
        input_reference=f"urn:hipercare:object:{uuid4()}",
    )
    recommendation = AIRecommendation(
        organization=organization,
        patient=patient,
        job=job,
        status=AIRecommendation.Status.ACCEPTED,
        use_case="chart_summary",
        schema_version="1.0.0",
        input_snapshot_hash="0" * 64,
        structured_output={"summary": "synthetic"},
        provider="disabled",
        model_version="disabled",
        prompt_version="foundation-1",
        reviewed_at=datetime.now(UTC),
    )
    with pytest.raises(ValidationError):
        recommendation.full_clean()

    valid_job = AsyncJob.objects.create(
        organization=organization,
        requested_by=requested_by,
        job_type=AsyncJob.Type.AI_DRAFT_DOCUMENTATION_V1,
        idempotency_key="synthetic-2",
        input_reference=f"urn:hipercare:object:{uuid4()}",
    )
    draft = AIRecommendation.objects.create(
        organization=organization,
        patient=patient,
        job=valid_job,
        use_case="chart_summary",
        schema_version="1.0.0",
        input_snapshot_hash="1" * 64,
        structured_output={"summary": "synthetic"},
        provider="disabled",
        model_version="disabled",
        prompt_version="foundation-1",
        validator_versions=["foundation-1.0.0"],
    )
    assert draft.status == AIRecommendation.Status.DRAFT

    draft.execution_runtime = "hiperhealth"
    with pytest.raises(ValidationError, match="runtime, stage, and pipeline"):
        draft.full_clean()
    draft.execution_runtime_version = "0.7.0"
    draft.pipeline_stage = "screening"
    draft.pipeline_version = "foundation-1"
    draft.full_clean()


def test_external_workflow_job_rejects_unversioned_or_invalid_metadata() -> None:
    organization = Organization.objects.create(slug="workflow-validation", name="Workflow")
    job = WorkflowJob(
        organization=organization,
        kind="ehr_import_coordination",
        idempotency_key="synthetic-workflow-key",
        requested_stage="Screening",
        pipeline_version="foundation-1",
        input_snapshot_hash="not-a-digest",
    )
    with pytest.raises(ValidationError):
        job.full_clean()
