from __future__ import annotations

import hashlib
from collections.abc import Mapping
from uuid import UUID

from django.conf import settings

from hipercare.patients.models import Patient

from .contracts import (
    ClinicalContextRequest,
    ClinicalRepository,
    ClinicalSnapshotManifest,
    RepositoryOperation,
    RepositoryReconciliationRequired,
    RepositoryResourceNotFound,
    RepositoryVersionConflict,
    ResolvedClinicalContext,
    UnsupportedRepository,
)
from .models import (
    OPENEMR_82_REPOSITORY_KEY,
    ExternalRepositoryConfiguration,
    ExternalResourceLink,
)
from .transport import FHIRTransport

FOUNDATION_OPERATIONS = frozenset(
    {
        RepositoryOperation.RESOLVE_CONTEXT,
        RepositoryOperation.READ_SNAPSHOT_MANIFEST,
    }
)


class NativeClinicalRepository(ClinicalRepository):
    key = "native"

    @property
    def operations(self) -> frozenset[RepositoryOperation]:
        return FOUNDATION_OPERATIONS

    def resolve_context(self, request: ClinicalContextRequest) -> ResolvedClinicalContext:
        patient = Patient.objects.filter(
            id=request.patient_id,
            organization_id=request.organization_id,
            status=Patient.Status.ACTIVE,
        ).first()
        if patient is None:
            raise RepositoryResourceNotFound("Clinical context was not found")
        return ResolvedClinicalContext(
            repository_key=self.key,
            organization_id=request.organization_id,
            patient_id=patient.id,
            encounter_id=request.encounter_id,
            purpose_of_use=request.purpose_of_use,
            source_version=patient.updated_at.isoformat(),
            resource_references=(f"Patient/{patient.id}",),
        )

    def build_snapshot_manifest(self, context: ResolvedClinicalContext) -> ClinicalSnapshotManifest:
        return ClinicalSnapshotManifest(
            schema_version="1.0.0",
            repository_key=self.key,
            patient_id=context.patient_id,
            purpose_of_use=context.purpose_of_use,
            source_version=context.source_version,
            resource_references=context.resource_references,
        )


class SyntheticFHIRRepository(ClinicalRepository):
    """A deterministic contract-test adapter; never a deployable EHR connector."""

    key = "synthetic-fhir"

    def __init__(self, patients: Mapping[UUID, Mapping[str, object]]) -> None:
        if not settings.HIPERCARE_ALLOW_SYNTHETIC_FHIR:
            raise UnsupportedRepository("The synthetic FHIR adapter is disabled")
        self._patients = dict(patients)

    @property
    def operations(self) -> frozenset[RepositoryOperation]:
        return FOUNDATION_OPERATIONS

    def resolve_context(self, request: ClinicalContextRequest) -> ResolvedClinicalContext:
        patient = self._patients.get(request.patient_id)
        organization_reference = (
            patient.get("managingOrganization") if isinstance(patient, Mapping) else None
        )
        meta = patient.get("meta") if isinstance(patient, Mapping) else None
        version_id = meta.get("versionId") if isinstance(meta, Mapping) else None
        if (
            not isinstance(patient, Mapping)
            or patient.get("resourceType") != "Patient"
            or patient.get("id") != str(request.patient_id)
            or not isinstance(organization_reference, Mapping)
            or organization_reference.get("reference") != f"Organization/{request.organization_id}"
            or not isinstance(meta, Mapping)
            or not isinstance(version_id, str)
        ):
            raise RepositoryResourceNotFound("Clinical context was not found")
        return ResolvedClinicalContext(
            repository_key=self.key,
            organization_id=request.organization_id,
            patient_id=request.patient_id,
            encounter_id=request.encounter_id,
            purpose_of_use=request.purpose_of_use,
            source_version=version_id,
            resource_references=(f"Patient/{request.patient_id}",),
        )

    def build_snapshot_manifest(self, context: ResolvedClinicalContext) -> ClinicalSnapshotManifest:
        return ClinicalSnapshotManifest(
            schema_version="1.0.0",
            repository_key=self.key,
            patient_id=context.patient_id,
            purpose_of_use=context.purpose_of_use,
            source_version=context.source_version,
            resource_references=context.resource_references,
        )


class OpenEMR82Repository(ClinicalRepository):
    """Read-only first-pilot boundary; transport authentication lives outside this adapter."""

    key = OPENEMR_82_REPOSITORY_KEY

    def __init__(
        self,
        configuration: ExternalRepositoryConfiguration,
        transport: FHIRTransport,
    ) -> None:
        self.configuration = configuration
        self.transport = transport

    @property
    def operations(self) -> frozenset[RepositoryOperation]:
        return FOUNDATION_OPERATIONS

    def _link_for(self, *, resource_type: str, local_resource_id: UUID) -> ExternalResourceLink:
        link = ExternalResourceLink.objects.filter(
            organization_id=self.configuration.organization_id,
            repository_key=self.key,
            resource_type=resource_type,
            local_resource_id=local_resource_id,
        ).first()
        if link is None:
            raise RepositoryResourceNotFound("Clinical context was not found")
        if link.reconciliation_state != ExternalResourceLink.ReconciliationState.SYNCHRONIZED:
            raise RepositoryReconciliationRequired("External resource requires reconciliation")
        return link

    def _read_versioned_resource(
        self,
        link: ExternalResourceLink,
    ) -> tuple[Mapping[str, object], str, str]:
        resource = self.transport.read(link.resource_type, link.external_identifier)
        meta = resource.get("meta") if isinstance(resource, Mapping) else None
        version_id = meta.get("versionId") if isinstance(meta, Mapping) else None
        if (
            not isinstance(resource, Mapping)
            or resource.get("resourceType") != link.resource_type
            or resource.get("id") != link.external_identifier
            or not isinstance(version_id, str)
            or not version_id
        ):
            raise RepositoryResourceNotFound("Clinical context was not found")
        if link.source_version and link.source_version != version_id:
            raise RepositoryVersionConflict("External resource version changed")
        reference = f"{link.resource_type}/{link.external_identifier}"
        return resource, version_id, reference

    @staticmethod
    def _reference(resource: Mapping[str, object], field: str) -> str | None:
        value = resource.get(field)
        reference = value.get("reference") if isinstance(value, Mapping) else None
        return reference if isinstance(reference, str) else None

    def resolve_context(self, request: ClinicalContextRequest) -> ResolvedClinicalContext:
        if not self.configuration.is_enabled:
            raise UnsupportedRepository("The OpenEMR adapter is not enabled")
        if request.organization_id != self.configuration.organization_id:
            raise RepositoryResourceNotFound("Clinical context was not found")
        if not Patient.objects.filter(
            id=request.patient_id,
            organization_id=request.organization_id,
            status=Patient.Status.ACTIVE,
        ).exists():
            raise RepositoryResourceNotFound("Clinical context was not found")

        patient_link = self._link_for(
            resource_type="Patient",
            local_resource_id=request.patient_id,
        )
        patient, patient_version, patient_reference = self._read_versioned_resource(patient_link)
        organization_reference = (
            f"Organization/{self.configuration.external_organization_identifier}"
        )
        if self._reference(patient, "managingOrganization") != organization_reference:
            raise RepositoryResourceNotFound("Clinical context was not found")

        version_entries = [(patient_reference, patient_version)]
        resource_references = [patient_reference]
        if request.encounter_id is not None:
            encounter_link = self._link_for(
                resource_type="Encounter",
                local_resource_id=request.encounter_id,
            )
            encounter, encounter_version, encounter_reference = self._read_versioned_resource(
                encounter_link
            )
            if (
                self._reference(encounter, "subject") != patient_reference
                or self._reference(encounter, "serviceProvider") != organization_reference
            ):
                raise RepositoryResourceNotFound("Clinical context was not found")
            version_entries.append((encounter_reference, encounter_version))
            resource_references.append(encounter_reference)

        version_manifest = "\n".join(
            f"{reference}|{version}" for reference, version in version_entries
        )
        source_version = hashlib.sha256(version_manifest.encode()).hexdigest()
        return ResolvedClinicalContext(
            repository_key=self.key,
            organization_id=request.organization_id,
            patient_id=request.patient_id,
            encounter_id=request.encounter_id,
            purpose_of_use=request.purpose_of_use,
            source_version=source_version,
            resource_references=tuple(resource_references),
        )

    def build_snapshot_manifest(self, context: ResolvedClinicalContext) -> ClinicalSnapshotManifest:
        if (
            context.repository_key != self.key
            or context.organization_id != self.configuration.organization_id
        ):
            raise UnsupportedRepository("Clinical context belongs to another repository")
        return ClinicalSnapshotManifest(
            schema_version="1.0.0",
            repository_key=self.key,
            patient_id=context.patient_id,
            purpose_of_use=context.purpose_of_use,
            source_version=context.source_version,
            resource_references=context.resource_references,
        )
