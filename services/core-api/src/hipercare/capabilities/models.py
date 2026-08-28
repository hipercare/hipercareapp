from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from hipercare.common.models import UUIDTimeStampedModel
from hipercare.jurisdictions.registry import UnsupportedCountryPack, resolve_country_pack
from hipercare.organizations.models import Organization


class DeploymentMode(models.TextChoices):
    NATIVE = "native", "HiPerCare Native"
    CONNECTED = "connected", "HiPerCare Connected"


class CareSettingProfile(models.TextChoices):
    SOLO = "solo", "Solo practice"
    CLINIC = "clinic", "Clinic"
    HOSPITAL_CONNECTED = "hospital_connected", "Hospital connected"
    HOSPITAL_NATIVE = "hospital_native", "Hospital native (future)"


class Capability(models.TextChoices):
    PATIENTS_READ = "patients.read", "Read patients"
    ENCOUNTERS_OUTPATIENT = "encounters.outpatient", "Outpatient encounters"
    ENCOUNTERS_INPATIENT = "encounters.inpatient", "Inpatient encounters"
    SCHEDULING = "scheduling", "Scheduling"
    CLINICAL_DOCUMENTS = "clinical-documents", "Clinical documents"
    ORDERS = "orders", "Orders"
    RESULTS = "results", "Results"
    LABORATORY = "laboratory", "Laboratory"
    IMAGING = "imaging", "Imaging"
    NURSING = "nursing", "Nursing"
    PHARMACY = "pharmacy", "Pharmacy"
    BILLING = "billing", "Billing"
    AI_DOCUMENTATION = "ai.documentation", "AI documentation"
    AI_EXTRACTION = "ai.extraction", "AI extraction"
    AI_DIAGNOSTICS = "ai.diagnostics", "AI diagnostics"
    EXTERNAL_EHR = "external-ehr", "External EHR"
    BREAK_GLASS = "break-glass", "Break glass"
    PATIENT_PORTAL = "patient-portal", "Patient portal"


CAPABILITY_VALUES = frozenset(Capability.values)

PROFILE_CAPABILITIES: dict[str, frozenset[str]] = {
    CareSettingProfile.SOLO: frozenset(
        {
            Capability.PATIENTS_READ,
            Capability.ENCOUNTERS_OUTPATIENT,
            Capability.SCHEDULING,
            Capability.CLINICAL_DOCUMENTS,
            Capability.RESULTS,
            Capability.AI_DOCUMENTATION,
            Capability.AI_EXTRACTION,
            Capability.PATIENT_PORTAL,
        }
    ),
    CareSettingProfile.CLINIC: frozenset(
        {
            Capability.PATIENTS_READ,
            Capability.ENCOUNTERS_OUTPATIENT,
            Capability.SCHEDULING,
            Capability.CLINICAL_DOCUMENTS,
            Capability.ORDERS,
            Capability.RESULTS,
            Capability.LABORATORY,
            Capability.IMAGING,
            Capability.BILLING,
            Capability.AI_DOCUMENTATION,
            Capability.AI_EXTRACTION,
            Capability.PATIENT_PORTAL,
        }
    ),
    CareSettingProfile.HOSPITAL_CONNECTED: frozenset(CAPABILITY_VALUES),
    CareSettingProfile.HOSPITAL_NATIVE: frozenset(CAPABILITY_VALUES - {Capability.EXTERNAL_EHR}),
}


class DeploymentConfiguration(UUIDTimeStampedModel):
    organization = models.OneToOneField(
        Organization, on_delete=models.PROTECT, related_name="deployment_configuration"
    )
    mode = models.CharField(max_length=16, choices=DeploymentMode.choices)
    profile = models.CharField(max_length=32, choices=CareSettingProfile.choices)
    repository_key = models.SlugField(max_length=80)
    jurisdiction_code = models.CharField(max_length=2, blank=True)
    country_pack_version = models.CharField(max_length=40, blank=True)
    enabled_capabilities = models.JSONField(default=list, blank=True)
    config_version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(config_version__gte=1),
                name="deployment_config_version_positive",
            ),
            models.CheckConstraint(
                condition=~Q(profile=CareSettingProfile.HOSPITAL_NATIVE, is_active=True),
                name="hospital_native_activation_disabled",
            ),
            models.CheckConstraint(
                condition=(Q(mode=DeploymentMode.NATIVE, repository_key="native"))
                | (Q(mode=DeploymentMode.CONNECTED) & ~Q(repository_key="native")),
                name="deployment_repository_matches_mode",
            ),
            models.CheckConstraint(
                condition=Q(is_active=False)
                | (Q(jurisdiction_code__in=["bo", "us"]) & ~Q(country_pack_version="")),
                name="active_deployment_has_country_pack",
            ),
        ]

    def clean(self) -> None:
        if bool(self.jurisdiction_code) != bool(self.country_pack_version):
            raise ValidationError(
                {
                    "country_pack_version": (
                        "Jurisdiction code and country-pack version must be configured together"
                    )
                }
            )
        if self.jurisdiction_code:
            try:
                resolve_country_pack(self.jurisdiction_code, self.country_pack_version)
            except UnsupportedCountryPack as exc:
                raise ValidationError({"jurisdiction_code": str(exc)}) from exc
        elif self.is_active:
            raise ValidationError(
                {"jurisdiction_code": "An active deployment requires a supported country pack"}
            )

        capabilities = self.enabled_capabilities
        if not isinstance(capabilities, list) or any(
            not isinstance(value, str) for value in capabilities
        ):
            raise ValidationError(
                {"enabled_capabilities": "Capabilities must be a list of registry keys"}
            )
        if len(capabilities) != len(set(capabilities)):
            raise ValidationError({"enabled_capabilities": "Capabilities must be unique"})
        unknown = set(capabilities) - CAPABILITY_VALUES
        if unknown:
            raise ValidationError(
                {"enabled_capabilities": f"Unknown capabilities: {sorted(unknown)}"}
            )
        if self.profile not in PROFILE_CAPABILITIES:
            return
        profile_capabilities = set(PROFILE_CAPABILITIES[self.profile])
        if self.mode == DeploymentMode.CONNECTED:
            profile_capabilities.add(Capability.EXTERNAL_EHR)
        outside_profile = set(capabilities) - profile_capabilities
        if outside_profile:
            raise ValidationError(
                {
                    "enabled_capabilities": (
                        f"Capabilities are not supported by profile {self.profile}: "
                        f"{sorted(outside_profile)}"
                    )
                }
            )
        if (
            self.profile == CareSettingProfile.HOSPITAL_CONNECTED
            and self.mode != DeploymentMode.CONNECTED
        ):
            raise ValidationError({"profile": "Hospital-connected profile requires Connected mode"})
        if (
            self.profile == CareSettingProfile.HOSPITAL_NATIVE
            and self.mode != DeploymentMode.NATIVE
        ):
            raise ValidationError({"profile": "Hospital-native profile requires Native mode"})
        if self.mode == DeploymentMode.NATIVE and self.repository_key != "native":
            raise ValidationError({"repository_key": "Native mode requires the native repository"})
        if self.mode == DeploymentMode.CONNECTED and self.repository_key == "native":
            raise ValidationError(
                {"repository_key": "Connected mode requires an external repository"}
            )
        if self.repository_key == "synthetic-fhir" and not settings.HIPERCARE_ALLOW_SYNTHETIC_FHIR:
            raise ValidationError(
                {"repository_key": "The synthetic FHIR repository is restricted to tests"}
            )
        if self.config_version < 1:
            raise ValidationError({"config_version": "Configuration version must be positive"})
        if self.profile == CareSettingProfile.HOSPITAL_NATIVE and self.is_active:
            raise ValidationError(
                {
                    "is_active": (
                        "Hospital-native mode cannot be activated before its modules are validated"
                    )
                }
            )

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)
