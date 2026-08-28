from __future__ import annotations

from typing import TYPE_CHECKING

from django.conf import settings

from .adapters import NativeClinicalRepository, OpenEMR82Repository, SyntheticFHIRRepository
from .contracts import RepositoryOperation
from .models import AdapterConformance, ExternalRepositoryConfiguration

if TYPE_CHECKING:
    from hipercare.capabilities.models import DeploymentConfiguration


def repository_configuration_is_ready(configuration: DeploymentConfiguration) -> bool:
    """Report structural readiness only; every operation still needs authorization/transport."""
    if configuration.repository_key == NativeClinicalRepository.key:
        return True
    if configuration.repository_key == SyntheticFHIRRepository.key:
        return settings.HIPERCARE_ALLOW_SYNTHETIC_FHIR
    if configuration.repository_key != OpenEMR82Repository.key:
        return False
    if not settings.HIPERCARE_ENABLE_EXTERNAL_EHR:
        return False

    external_configuration = ExternalRepositoryConfiguration.objects.filter(
        organization_id=configuration.organization_id,
        repository_key=configuration.repository_key,
        is_enabled=True,
    ).first()
    if external_configuration is None:
        return False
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
    return (
        conformance is not None
        and isinstance(conformance.supported_operations, list)
        and required_operations.issubset(set(conformance.supported_operations))
    )
