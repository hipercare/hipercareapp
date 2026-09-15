from __future__ import annotations

from hipercare.clinical_repositories.readiness import repository_configuration_is_ready
from hipercare.jurisdictions.registry import UnsupportedCountryPack, resolve_country_pack
from hipercare.organizations.models import Membership

from .models import Capability, DeploymentConfiguration

ROLE_CAPABILITIES: dict[str, frozenset[str]] = {
    Membership.Role.PHYSICIAN: frozenset(Capability.values),
    Membership.Role.NURSE: frozenset(
        {
            Capability.PATIENTS_READ,
            Capability.ENCOUNTERS_OUTPATIENT,
            Capability.ENCOUNTERS_INPATIENT,
            Capability.CLINICAL_DOCUMENTS,
            Capability.ORDERS,
            Capability.RESULTS,
            Capability.LABORATORY,
            Capability.IMAGING,
            Capability.NURSING,
            Capability.BREAK_GLASS,
        }
    ),
    Membership.Role.REVIEWER: frozenset(
        {
            Capability.PATIENTS_READ,
            Capability.CLINICAL_DOCUMENTS,
            Capability.RESULTS,
            Capability.AI_DOCUMENTATION,
            Capability.AI_EXTRACTION,
            Capability.AI_DIAGNOSTICS,
        }
    ),
    Membership.Role.ADMINISTRATOR: frozenset(Capability.values),
    Membership.Role.PATIENT: frozenset({Capability.PATIENT_PORTAL}),
}


def usable_configuration(
    configuration: DeploymentConfiguration | None,
) -> DeploymentConfiguration | None:
    if configuration is None or not configuration.is_active:
        return None
    try:
        resolve_country_pack(configuration.jurisdiction_code, configuration.country_pack_version)
    except UnsupportedCountryPack:
        return None
    if not repository_configuration_is_ready(configuration):
        return None
    return configuration


def effective_capabilities(
    membership: Membership, configuration: DeploymentConfiguration | None
) -> tuple[str, ...]:
    """Return an allowlist; resource-level policy is still required per operation."""
    configuration = usable_configuration(configuration)
    if not membership.is_active or configuration is None:
        return ()
    enabled = set(configuration.enabled_capabilities)
    permitted_for_role = ROLE_CAPABILITIES.get(membership.role, frozenset())
    return tuple(sorted(enabled & permitted_for_role))
