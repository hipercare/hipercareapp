from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from django.core.exceptions import ValidationError
from django.test import override_settings
from hipercare.capabilities.models import (
    Capability,
    CareSettingProfile,
    DeploymentConfiguration,
    DeploymentMode,
)
from hipercare.capabilities.services import usable_configuration
from hipercare.clinical_repositories.contracts import (
    ClinicalContextRequest,
    RepositoryNotConfigured,
    RepositoryOperation,
    RepositoryReconciliationRequired,
    RepositoryResourceNotFound,
    RepositoryTransportUnavailable,
    RepositoryVersionConflict,
    UnsupportedRepository,
)
from hipercare.clinical_repositories.models import (
    FHIR_R4_VERSION,
    OPENEMR_82_ADAPTER_VERSION,
    OPENEMR_82_REPOSITORY_KEY,
    AdapterConformance,
    ExternalRepositoryConfiguration,
    ExternalResourceLink,
)
from hipercare.clinical_repositories.registry import repository_for_configuration
from hipercare.clinical_repositories.transport import SyntheticFHIRTransport
from hipercare.integrations.models import OutboxEvent, WorkflowCallbackReceipt, WorkflowJob
from hipercare.integrations.services import (
    WorkflowCallback,
    apply_workflow_callback,
    enqueue_workflow_job,
)
from hipercare.jurisdictions.registry import (
    BO_FOUNDATION,
    US_FOUNDATION,
    UnsupportedCountryPack,
    resolve_country_pack,
)
from hipercare.organizations.models import Organization
from hipercare.patients.models import Patient

pytestmark = pytest.mark.django_db


def test_country_packs_are_exact_and_active_deployments_fail_closed() -> None:
    assert resolve_country_pack("us", "foundation-1") == US_FOUNDATION
    assert resolve_country_pack("bo", "foundation-1") == BO_FOUNDATION
    with pytest.raises(UnsupportedCountryPack):
        resolve_country_pack("us", "latest")

    organization = Organization.objects.create(slug="missing-country", name="Missing Country")
    configuration = DeploymentConfiguration(
        organization=organization,
        mode=DeploymentMode.CONNECTED,
        profile=CareSettingProfile.CLINIC,
        repository_key=OPENEMR_82_REPOSITORY_KEY,
        enabled_capabilities=[Capability.PATIENTS_READ],
        is_active=True,
    )
    with pytest.raises(ValidationError, match="supported country pack"):
        configuration.full_clean()

    configuration.jurisdiction_code = "us"
    configuration.country_pack_version = "unreviewed"
    with pytest.raises(ValidationError, match="Unsupported country pack"):
        configuration.full_clean()

    valid = DeploymentConfiguration.objects.create(
        organization=organization,
        mode=DeploymentMode.NATIVE,
        profile=CareSettingProfile.CLINIC,
        repository_key="native",
        jurisdiction_code="us",
        country_pack_version="foundation-1",
        is_active=True,
    )
    DeploymentConfiguration.objects.filter(pk=valid.pk).update(country_pack_version="unreviewed")
    valid.refresh_from_db()
    assert usable_configuration(valid) is None
    with pytest.raises(RepositoryNotConfigured):
        repository_for_configuration(valid)


def _openemr_foundation() -> tuple[
    Organization,
    Patient,
    DeploymentConfiguration,
    ExternalRepositoryConfiguration,
    UUID,
]:
    organization = Organization.objects.create(slug="openemr-clinic", name="OpenEMR Clinic")
    patient = Patient.objects.create(organization=organization)
    deployment = DeploymentConfiguration.objects.create(
        organization=organization,
        mode=DeploymentMode.CONNECTED,
        profile=CareSettingProfile.CLINIC,
        repository_key=OPENEMR_82_REPOSITORY_KEY,
        jurisdiction_code="us",
        country_pack_version="foundation-1",
        enabled_capabilities=[
            Capability.PATIENTS_READ,
            Capability.ENCOUNTERS_OUTPATIENT,
            Capability.EXTERNAL_EHR,
        ],
        is_active=True,
    )
    AdapterConformance.objects.create(
        organization=organization,
        repository_key=OPENEMR_82_REPOSITORY_KEY,
        adapter_version=OPENEMR_82_ADAPTER_VERSION,
        fhir_version=FHIR_R4_VERSION,
        supported_operations=[
            RepositoryOperation.RESOLVE_CONTEXT,
            RepositoryOperation.READ_SNAPSHOT_MANIFEST,
        ],
        is_approved=True,
        checked_at=datetime(2026, 8, 18, tzinfo=UTC),
    )
    external_configuration = ExternalRepositoryConfiguration.objects.create(
        organization=organization,
        base_url="https://openemr.example.invalid/apis/default/fhir",
        external_organization_identifier="clinic-a",
        service_identity_alias="openemr-pilot-reader",
        is_enabled=True,
    )
    assert usable_configuration(deployment) == deployment
    encounter_id = uuid4()
    ExternalResourceLink.objects.create(
        organization=organization,
        repository_key=OPENEMR_82_REPOSITORY_KEY,
        resource_type="Patient",
        local_resource_id=patient.id,
        external_identifier="patient-123",
        source_version="patient-v1",
    )
    ExternalResourceLink.objects.create(
        organization=organization,
        repository_key=OPENEMR_82_REPOSITORY_KEY,
        resource_type="Encounter",
        local_resource_id=encounter_id,
        external_identifier="encounter-456",
        source_version="encounter-v1",
    )
    return organization, patient, deployment, external_configuration, encounter_id


def _openemr_transport(
    *,
    patient_version: str = "patient-v1",
    external_organization_identifier: str = "clinic-a",
) -> SyntheticFHIRTransport:
    return SyntheticFHIRTransport(
        {
            ("Patient", "patient-123"): {
                "resourceType": "Patient",
                "id": "patient-123",
                "meta": {"versionId": patient_version},
                "managingOrganization": {
                    "reference": f"Organization/{external_organization_identifier}"
                },
            },
            ("Encounter", "encounter-456"): {
                "resourceType": "Encounter",
                "id": "encounter-456",
                "meta": {"versionId": "encounter-v1"},
                "subject": {"reference": "Patient/patient-123"},
                "serviceProvider": {
                    "reference": f"Organization/{external_organization_identifier}"
                },
            },
        }
    )


@override_settings(HIPERCARE_ENABLE_EXTERNAL_EHR=True)
def test_openemr_adapter_builds_a_source_versioned_manifest_without_network() -> None:
    organization, patient, deployment, _, encounter_id = _openemr_foundation()
    with pytest.raises(ValidationError):
        ExternalResourceLink.objects.create(
            organization=organization,
            repository_key=OPENEMR_82_REPOSITORY_KEY,
            resource_type="Patient",
            local_resource_id=patient.id,
            external_identifier="ambiguous-patient-link",
        )
    with pytest.raises(RepositoryTransportUnavailable):
        repository_for_configuration(deployment)
    repository = repository_for_configuration(
        deployment,
        fhir_transport=_openemr_transport(),
    )
    context = repository.resolve_context(
        ClinicalContextRequest(
            organization_id=organization.id,
            patient_id=patient.id,
            encounter_id=encounter_id,
            purpose_of_use="synthetic-pilot-conformance",
        )
    )
    manifest = repository.build_snapshot_manifest(context)

    assert len(manifest.source_version) == 64
    assert manifest.resource_references == (
        "Patient/patient-123",
        "Encounter/encounter-456",
    )
    assert repository.operations == {
        RepositoryOperation.RESOLVE_CONTEXT,
        RepositoryOperation.READ_SNAPSHOT_MANIFEST,
    }

    other = Organization.objects.create(slug="other-openemr", name="Other OpenEMR")
    with pytest.raises(RepositoryResourceNotFound):
        repository.resolve_context(
            ClinicalContextRequest(
                organization_id=other.id,
                patient_id=patient.id,
                purpose_of_use="synthetic-pilot-conformance",
            )
        )

    wrong_tenant_repository = repository_for_configuration(
        deployment,
        fhir_transport=_openemr_transport(external_organization_identifier="other-clinic"),
    )
    with pytest.raises(RepositoryResourceNotFound):
        wrong_tenant_repository.resolve_context(
            ClinicalContextRequest(
                organization_id=organization.id,
                patient_id=patient.id,
                purpose_of_use="synthetic-pilot-conformance",
            )
        )


@override_settings(HIPERCARE_ENABLE_EXTERNAL_EHR=True)
def test_openemr_adapter_fails_closed_on_reconciliation_and_version_drift() -> None:
    organization, patient, deployment, _, _ = _openemr_foundation()
    link = ExternalResourceLink.objects.get(resource_type="Patient")
    link.reconciliation_state = ExternalResourceLink.ReconciliationState.CONFLICT
    link.save(update_fields=["reconciliation_state", "updated_at"])
    repository = repository_for_configuration(deployment, fhir_transport=_openemr_transport())
    request = ClinicalContextRequest(
        organization_id=organization.id,
        patient_id=patient.id,
        purpose_of_use="synthetic-pilot-conformance",
    )
    with pytest.raises(RepositoryReconciliationRequired):
        repository.resolve_context(request)

    link.reconciliation_state = ExternalResourceLink.ReconciliationState.SYNCHRONIZED
    link.save(update_fields=["reconciliation_state", "updated_at"])
    repository = repository_for_configuration(
        deployment,
        fhir_transport=_openemr_transport(patient_version="patient-v2"),
    )
    with pytest.raises(RepositoryVersionConflict):
        repository.resolve_context(request)


def test_openemr_configuration_and_transport_are_disabled_by_default() -> None:
    organization = Organization.objects.create(slug="disabled-openemr", name="Disabled OpenEMR")
    configuration = ExternalRepositoryConfiguration(
        organization=organization,
        base_url="https://user:secret@openemr.example.invalid/fhir?token=secret",
        external_organization_identifier="clinic-a",
        service_identity_alias="openemr-pilot-reader",
        is_enabled=True,
    )
    with pytest.raises(ValidationError):
        configuration.full_clean()

    deployment = DeploymentConfiguration.objects.create(
        organization=organization,
        mode=DeploymentMode.CONNECTED,
        profile=CareSettingProfile.CLINIC,
        repository_key=OPENEMR_82_REPOSITORY_KEY,
        jurisdiction_code="bo",
        country_pack_version="foundation-1",
        is_active=True,
    )
    with pytest.raises(UnsupportedRepository):
        repository_for_configuration(deployment, fhir_transport=None)


def test_n8n_job_envelope_and_callbacks_are_opaque_and_replay_safe() -> None:
    organization = Organization.objects.create(slug="workflow-clinic", name="Workflow Clinic")
    with override_settings(HIPERCARE_ALLOW_SYNTHETIC_WORKFLOW_ENQUEUE=False):
        with pytest.raises(ValidationError, match="disabled"):
            enqueue_workflow_job(
                organization=organization,
                kind="ehr_import_coordination",
                idempotency_key="synthetic-disabled-job-0001",
                requested_action="coordinate_import",
                workflow_version="external-integration-router-1",
                input_snapshot_hash="1" * 64,
            )
    job = enqueue_workflow_job(
        organization=organization,
        kind="ehr_import_coordination",
        idempotency_key="synthetic-job-0001",
        requested_action="coordinate_import",
        workflow_version="external-integration-router-1",
        input_snapshot_hash="1" * 64,
    )
    event = OutboxEvent.objects.get(aggregate_id=job.id)
    assert event.event_type == "hipercare.workflow.job.requested.v1"
    assert set(event.payload) == {
        "job_id",
        "idempotency_key",
        "requested_action",
        "workflow_version",
        "callback_route",
    }
    assert event.payload["workflow_version"] == "external-integration-router-1"
    assert not any("patient" in key or "clinical" in key for key in event.payload)
    repeated_job = enqueue_workflow_job(
        organization=organization,
        kind="ehr_import_coordination",
        idempotency_key="synthetic-job-0001",
        requested_action="coordinate_import",
        workflow_version="external-integration-router-1",
        input_snapshot_hash="1" * 64,
    )
    assert repeated_job.id == job.id
    assert OutboxEvent.objects.filter(aggregate_id=job.id).count() == 1
    with pytest.raises(ValidationError, match="different parameters"):
        enqueue_workflow_job(
            organization=organization,
            kind="ehr_import_coordination",
            idempotency_key="synthetic-job-0001",
            requested_action="coordinate_import",
            workflow_version="external-integration-router-1",
            input_snapshot_hash="2" * 64,
        )
    with pytest.raises(ValidationError, match="Unsupported workflow version"):
        enqueue_workflow_job(
            organization=organization,
            kind="ehr_import_coordination",
            idempotency_key="synthetic-job-unknown-0001",
            requested_action="coordinate_import",
            workflow_version="latest",
            input_snapshot_hash="1" * 64,
        )

    other_organization = Organization.objects.create(
        slug="other-workflow-clinic", name="Other Workflow Clinic"
    )
    with pytest.raises(ValidationError, match="organizations must match"):
        WorkflowCallbackReceipt(
            organization=other_organization,
            job=job,
            external_event_id=uuid4(),
            idempotency_key="synthetic-cross-tenant-1",
            workflow_version="external-integration-router-1",
            outcome=WorkflowCallbackReceipt.Outcome.STARTED,
        ).full_clean()

    with pytest.raises(ValidationError, match="not found"):
        apply_workflow_callback(
            WorkflowCallback(
                job_id=uuid4(),
                external_event_id=uuid4(),
                idempotency_key="synthetic-unknown-job-1",
                workflow_version="external-integration-router-1",
                outcome=WorkflowCallbackReceipt.Outcome.STARTED,
            )
        )

    with pytest.raises(ValidationError, match="version"):
        apply_workflow_callback(
            WorkflowCallback(
                job_id=job.id,
                external_event_id=uuid4(),
                idempotency_key="synthetic-wrong-version-1",
                workflow_version="external-integration-router-2",
                outcome=WorkflowCallbackReceipt.Outcome.STARTED,
            )
        )

    started_event_id = uuid4()
    started = WorkflowCallback(
        job_id=job.id,
        external_event_id=started_event_id,
        idempotency_key="synthetic-start-1",
        workflow_version="external-integration-router-1",
        outcome=WorkflowCallbackReceipt.Outcome.STARTED,
    )
    first_receipt = apply_workflow_callback(started)
    assert apply_workflow_callback(started).id == first_receipt.id
    with pytest.raises(ValidationError, match="replay"):
        apply_workflow_callback(
            WorkflowCallback(
                job_id=job.id,
                external_event_id=started_event_id,
                idempotency_key="synthetic-changed-replay-1",
                workflow_version="external-integration-router-1",
                outcome=WorkflowCallbackReceipt.Outcome.STARTED,
            )
        )
    job.refresh_from_db()
    assert job.state == WorkflowJob.State.RUNNING

    apply_workflow_callback(
        WorkflowCallback(
            job_id=job.id,
            external_event_id=uuid4(),
            idempotency_key="synthetic-success-1",
            workflow_version="external-integration-router-1",
            outcome=WorkflowCallbackReceipt.Outcome.SUCCEEDED,
        )
    )
    job.refresh_from_db()
    assert job.state == WorkflowJob.State.SUCCEEDED

    with pytest.raises(ValidationError, match="terminal"):
        apply_workflow_callback(
            WorkflowCallback(
                job_id=job.id,
                external_event_id=uuid4(),
                idempotency_key="synthetic-failure-1",
                workflow_version="external-integration-router-1",
                outcome=WorkflowCallbackReceipt.Outcome.FAILED,
                error_code="workflow.transport",
                retryable=True,
            )
        )
