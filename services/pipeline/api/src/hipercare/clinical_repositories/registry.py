from __future__ import annotations

from collections.abc import Iterable
from uuid import UUID

from hipercare.capabilities.models import DeploymentConfiguration
from hipercare.jurisdictions.registry import UnsupportedCountryPack, resolve_country_pack

from .adapters import NativeClinicalRepository, OpenEMR82Repository, SyntheticFHIRRepository
from .contracts import (
    ClinicalRepository,
    RepositoryNotConfigured,
    RepositoryOperation,
    RepositoryTransportUnavailable,
    UnsupportedRepository,
)
from .models import AdapterConformance, ExternalRepositoryConfiguration
from .readiness import repository_configuration_is_ready
from .transport import FHIRTransport


def repository_for_configuration(
    configuration: DeploymentConfiguration | None,
    *,
    synthetic_patient_ids: Iterable[UUID] = (),
    fhir_transport: FHIRTransport | None = None,
) -> ClinicalRepository:
    if configuration is None or not configuration.is_active:
        raise RepositoryNotConfigured("No active clinical repository is configured")
    try:
        resolve_country_pack(configuration.jurisdiction_code, configuration.country_pack_version)
    except UnsupportedCountryPack as exc:
        raise RepositoryNotConfigured("No supported country pack is configured") from exc
    if not repository_configuration_is_ready(configuration):
        raise UnsupportedRepository("The configured clinical repository adapter is unavailable")
    if configuration.repository_key == NativeClinicalRepository.key:
        return NativeClinicalRepository()
    if configuration.repository_key == SyntheticFHIRRepository.key:
        return SyntheticFHIRRepository(
            {
                patient_id: {
                    "resourceType": "Patient",
                    "id": str(patient_id),
                    "meta": {"versionId": "synthetic-fhir-r4-v1"},
                    "managingOrganization": {
                        "reference": f"Organization/{configuration.organization_id}"
                    },
                }
                for patient_id in synthetic_patient_ids
            }
        )
    if configuration.repository_key == OpenEMR82Repository.key:
        external_configuration = ExternalRepositoryConfiguration.objects.filter(
            organization_id=configuration.organization_id,
            repository_key=configuration.repository_key,
            is_enabled=True,
        ).first()
        if external_configuration is None:
            raise UnsupportedRepository("The OpenEMR adapter is not enabled")
        conformance = AdapterConformance.objects.filter(
            organization_id=configuration.organization_id,
            repository_key=configuration.repository_key,
            adapter_version=external_configuration.adapter_version,
            fhir_version=external_configuration.fhir_version,
            is_approved=True,
        ).first()
        required_operations = {
            RepositoryOperation.RESOLVE_CONTEXT.value,
            RepositoryOperation.READ_SNAPSHOT_MANIFEST.value,
        }
        if (
            conformance is None
            or not isinstance(conformance.supported_operations, list)
            or not required_operations.issubset(set(conformance.supported_operations))
        ):
            raise UnsupportedRepository("The OpenEMR adapter has no approved conformance record")
        if fhir_transport is None:
            raise RepositoryTransportUnavailable("External FHIR transport is unavailable")
        return OpenEMR82Repository(external_configuration, fhir_transport)
    raise UnsupportedRepository("The configured clinical repository adapter is unavailable")
