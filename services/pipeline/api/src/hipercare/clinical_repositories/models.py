from __future__ import annotations

import re
from urllib.parse import urlparse

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from hipercare.common.models import UUIDTimeStampedModel
from hipercare.organizations.models import Organization

from .contracts import RepositoryOperation

OPERATION_VALUES = frozenset(operation.value for operation in RepositoryOperation)
OPENEMR_82_REPOSITORY_KEY = "openemr-8-2"
OPENEMR_82_ADAPTER_VERSION = "foundation-1"
FHIR_R4_VERSION = "4.0.1"


class AdapterConformance(UUIDTimeStampedModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="repository_conformance_records"
    )
    repository_key = models.SlugField(max_length=80)
    adapter_version = models.CharField(max_length=80)
    fhir_version = models.CharField(max_length=24, blank=True)
    supported_operations = models.JSONField(default=list)
    is_approved = models.BooleanField(default=False)
    checked_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "repository_key", "adapter_version"],
                name="repository_adapter_version_uniq",
            )
        ]

    def clean(self) -> None:
        operations = self.supported_operations
        if not isinstance(operations, list) or any(
            not isinstance(value, str) for value in operations
        ):
            raise ValidationError(
                {"supported_operations": "Supported operations must be registry keys"}
            )
        unknown = set(operations) - OPERATION_VALUES
        if unknown:
            raise ValidationError(
                {"supported_operations": f"Unknown operations: {sorted(unknown)}"}
            )
        if len(operations) != len(set(operations)):
            raise ValidationError({"supported_operations": "Supported operations must be unique"})

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class ExternalRepositoryConfiguration(UUIDTimeStampedModel):
    """Non-secret connection metadata for one organization's external repository."""

    organization = models.OneToOneField(
        Organization,
        on_delete=models.PROTECT,
        related_name="external_repository_configuration",
    )
    repository_key = models.SlugField(max_length=80, default=OPENEMR_82_REPOSITORY_KEY)
    adapter_version = models.CharField(max_length=80, default=OPENEMR_82_ADAPTER_VERSION)
    fhir_version = models.CharField(max_length=24, default=FHIR_R4_VERSION)
    base_url = models.URLField(max_length=500)
    external_organization_identifier = models.CharField(max_length=64)
    service_identity_alias = models.SlugField(
        max_length=80,
        help_text="Secret-manager identity alias only; never a token or credential value.",
    )
    is_enabled = models.BooleanField(default=False)

    def clean(self) -> None:
        errors: dict[str, str] = {}
        if self.repository_key != OPENEMR_82_REPOSITORY_KEY:
            errors["repository_key"] = "Only the reviewed OpenEMR 8.2 adapter key is supported"
        if self.adapter_version != OPENEMR_82_ADAPTER_VERSION:
            errors["adapter_version"] = "The OpenEMR adapter version must be pinned"
        if self.fhir_version != FHIR_R4_VERSION:
            errors["fhir_version"] = "The first OpenEMR adapter requires FHIR R4 4.0.1"

        parsed = urlparse(self.base_url)
        if (
            parsed.scheme != "https"
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.params
            or parsed.query
            or parsed.fragment
        ):
            errors["base_url"] = (
                "FHIR base URL must be HTTPS without credentials, parameters, query, or fragment"
            )
        if not re.fullmatch(r"[A-Za-z0-9.-]{1,64}", self.external_organization_identifier):
            errors["external_organization_identifier"] = "Expected a FHIR id"
        if not re.fullmatch(r"[a-z][a-z0-9-]{2,79}", self.service_identity_alias):
            errors["service_identity_alias"] = "Expected a stable non-secret identity alias"

        if self.is_enabled:
            if not settings.HIPERCARE_ENABLE_EXTERNAL_EHR:
                errors["is_enabled"] = "External EHR connectivity is disabled by deployment policy"
            deployment = getattr(self.organization, "deployment_configuration", None)
            if (
                deployment is None
                or not deployment.is_active
                or deployment.repository_key != self.repository_key
            ):
                errors["organization"] = (
                    "Enabled external configuration requires a matching active deployment"
                )
            conformance = AdapterConformance.objects.filter(
                organization_id=self.organization_id,
                repository_key=self.repository_key,
                adapter_version=self.adapter_version,
                fhir_version=self.fhir_version,
                is_approved=True,
            ).first()
            required = {
                RepositoryOperation.RESOLVE_CONTEXT.value,
                RepositoryOperation.READ_SNAPSHOT_MANIFEST.value,
            }
            if (
                conformance is None
                or not isinstance(conformance.supported_operations, list)
                or not required.issubset(set(conformance.supported_operations))
            ):
                errors["is_enabled"] = "Approved adapter conformance is required before enabling"
        if errors:
            raise ValidationError(errors)

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)


class ExternalResourceLink(UUIDTimeStampedModel):
    class ReconciliationState(models.TextChoices):
        SYNCHRONIZED = "synchronized", "Synchronized"
        PENDING = "pending", "Pending"
        CONFLICT = "conflict", "Conflict"
        FAILED = "failed", "Failed"

    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="external_resource_links"
    )
    repository_key = models.SlugField(max_length=80)
    resource_type = models.CharField(max_length=80)
    local_resource_id = models.UUIDField(null=True, blank=True)
    external_identifier = models.CharField(max_length=240)
    source_version = models.CharField(max_length=160, blank=True)
    reconciliation_state = models.CharField(
        max_length=16,
        choices=ReconciliationState.choices,
        default=ReconciliationState.SYNCHRONIZED,
    )
    idempotency_key = models.CharField(max_length=200, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "organization",
                    "repository_key",
                    "resource_type",
                    "external_identifier",
                ],
                name="external_repository_resource_uniq",
            ),
            models.UniqueConstraint(
                fields=[
                    "organization",
                    "repository_key",
                    "resource_type",
                    "local_resource_id",
                ],
                condition=models.Q(local_resource_id__isnull=False),
                name="external_local_resource_link_uniq",
            ),
        ]
        indexes = [
            models.Index(fields=["organization", "resource_type", "local_resource_id"]),
            models.Index(fields=["reconciliation_state", "updated_at"]),
        ]

    def clean(self) -> None:
        errors: dict[str, str] = {}
        if not re.fullmatch(r"[A-Z][A-Za-z0-9]{0,79}", self.resource_type):
            errors["resource_type"] = "Expected a FHIR resource type"
        if not re.fullmatch(r"[A-Za-z0-9.-]{1,64}", self.external_identifier):
            errors["external_identifier"] = "Expected a FHIR id"
        if self.resource_type in {"Patient", "Encounter"} and self.local_resource_id is None:
            errors["local_resource_id"] = "Pilot Patient and Encounter links require a local key"
        if errors:
            raise ValidationError(errors)

    def save(self, *args: object, **kwargs: object) -> None:
        self.full_clean()
        super().save(*args, **kwargs)
