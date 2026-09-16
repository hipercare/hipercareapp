"""Append-only synthetic governance facts, never a competing clinical chart.

The service boundary is not a sandbox against trusted Python or database owners.
No model is registered with Django admin. Do not use ORM to provision authority.
"""

from contextvars import ContextVar
from typing import ClassVar
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

writing = ContextVar("ehrfire_access_writing", default=False)


class FactQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise ValueError("Access facts are append-only")

    def delete(self):
        raise ValueError("Access facts are append-only")

    def bulk_create(self, *args, **kwargs):
        raise ValueError("Use the access service")

    def bulk_update(self, *args, **kwargs):
        raise ValueError("Access facts are append-only")


class Fact(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    tenant = models.ForeignKey("emrfire_tenancy.Tenant", on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    schema_version = models.CharField(max_length=16, default="1.0.0", editable=False)
    objects = FactQuerySet.as_manager()

    class Meta:
        abstract = True

    def __str__(self):
        return "Fact"

    def save(self, *args, **kwargs):
        if not writing.get() or not self._state.adding:
            raise ValueError("Use the append-only access service")
        self.full_clean()
        return super().save(*args, **kwargs)

    def clean(self):
        if self.schema_version != "1.0.0":
            raise ValidationError("Unsupported access fact version")
        for field in self._meta.fields:
            if field.many_to_one and issubclass(field.related_model, Fact):
                target = getattr(self, field.name)
                if target is not None and target.tenant_id != self.tenant_id:
                    raise ValidationError("Cross-tenant authority is not permitted")

    def delete(self, *args, **kwargs):
        raise ValueError("Access facts are append-only")


class AuthorityState(models.Model):
    tenant = models.OneToOneField(
        "emrfire_tenancy.Tenant", on_delete=models.PROTECT, primary_key=True
    )
    revision = models.PositiveBigIntegerField(default=0)
    event_sequence = models.PositiveBigIntegerField(default=0)
    policy = models.ForeignKey("PolicySet", on_delete=models.PROTECT, null=True, blank=True)

    def __str__(self):
        return "AuthorityState"


class Principal(Fact):
    subject = models.CharField(max_length=128, blank=True)
    kind = models.CharField(
        max_length=32,
        choices=[
            (v, v) for v in ("patient", "practitioner", "organization", "representative", "service")
        ],
    )
    evidence_id = models.UUIDField()
    expires_at = models.DateTimeField()

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=("tenant", "subject"),
                condition=~models.Q(subject=""),
                name="access_unique_subject",
            )
        ]

    def __str__(self):
        return "Principal"


class PrincipalLink(Fact):
    principal = models.ForeignKey(Principal, on_delete=models.PROTECT)
    resource_type = models.CharField(max_length=32)
    logical_id = models.CharField(max_length=64)
    resource_version_id = models.UUIDField()
    evidence_id = models.UUIDField()
    expires_at = models.DateTimeField()
    organization = models.ForeignKey(
        Principal,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="verified_role_links",
    )

    def __str__(self):
        return "PrincipalLink"


class RoleAssignment(Fact):
    principal = models.ForeignKey(Principal, on_delete=models.PROTECT)
    role = models.CharField(
        max_length=32, choices=[(v, v) for v in ("reader", "organization-delegate")]
    )
    organization = models.ForeignKey(
        Principal, on_delete=models.PROTECT, null=True, blank=True, related_name="role_members"
    )
    expires_at = models.DateTimeField()

    def __str__(self):
        return "RoleAssignment"


class CareRelationship(Fact):
    principal = models.ForeignKey(
        Principal, on_delete=models.PROTECT, related_name="care_assignments"
    )
    patient = models.ForeignKey(Principal, on_delete=models.PROTECT, related_name="care_recipients")
    organization = models.ForeignKey(
        Principal,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="care_organizations",
    )
    evidence_id = models.UUIDField()
    expires_at = models.DateTimeField()

    def __str__(self):
        return "CareRelationship"


class ResourceBinding(Fact):
    resource_type = models.CharField(max_length=32)
    logical_id = models.CharField(max_length=64)
    version = models.PositiveIntegerField()
    resource_version_id = models.UUIDField()
    content_hash = models.CharField(max_length=64)
    patient_id = models.CharField(max_length=64)
    classification = models.CharField(max_length=32, default="synthetic-only")

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=("tenant", "resource_version_id"), name="access_unique_binding"
            )
        ]

    def __str__(self):
        return "ResourceBinding"


class AccessGrant(Fact):
    grantor = models.ForeignKey(Principal, on_delete=models.PROTECT, related_name="issued_grants")
    grantee = models.ForeignKey(Principal, on_delete=models.PROTECT, related_name="received_grants")

    def __str__(self):
        return "AccessGrant"


class AccessGrantVersion(Fact):
    grant = models.ForeignKey(AccessGrant, on_delete=models.PROTECT, related_name="versions")
    number = models.PositiveIntegerField()
    state = models.CharField(
        max_length=16, choices=[(v, v) for v in ("pending", "active", "revoked")]
    )
    actions = models.JSONField()
    binding_ids = models.JSONField()
    purpose = models.CharField(max_length=32, default="synthetic-demo")
    expires_at = models.DateTimeField()
    actor = models.ForeignKey(Principal, on_delete=models.PROTECT)
    evidence_id = models.UUIDField()
    previous_hash = models.CharField(max_length=64, blank=True)
    content_hash = models.CharField(max_length=64)

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(fields=("grant", "number"), name="access_unique_grant_version")
        ]

    def __str__(self):
        return "AccessGrantVersion"


class PolicySet(Fact):
    pack_key = models.CharField(max_length=64)
    pack_version = models.CharField(max_length=32)
    pack_hash = models.CharField(max_length=64)
    evidence_id = models.UUIDField()

    def __str__(self):
        return "PolicySet"


class LegalAuthority(Fact):
    principal = models.ForeignKey(Principal, on_delete=models.PROTECT)
    evidence_id = models.UUIDField()
    policy_key = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    # Review evidence only. Never consumed as a grant by the synthetic backend.
    state = models.CharField(max_length=32, default="review-required", editable=False)

    def __str__(self):
        return "LegalAuthority"


class BreakGlassSession(Fact):
    principal = models.ForeignKey(Principal, on_delete=models.PROTECT)
    patient = models.ForeignKey(
        Principal, on_delete=models.PROTECT, related_name="emergency_requests"
    )
    reason_code = models.CharField(max_length=32, default="review-required")
    evidence_id = models.UUIDField()
    expires_at = models.DateTimeField()
    state = models.CharField(max_length=32, default="review-required", editable=False)

    def __str__(self):
        return "BreakGlassSession"


class Revocation(Fact):
    target_id = models.UUIDField()
    evidence_id = models.UUIDField()

    def __str__(self):
        return "Revocation"


class AccessDecisionRecord(Fact):
    sequence = models.PositiveBigIntegerField()
    correlation_id = models.UUIDField()
    principal_id = models.UUIDField(null=True, blank=True)
    action = models.CharField(max_length=32)
    resource_type = models.CharField(max_length=32, blank=True)
    permit = models.BooleanField(default=False)
    reason_code = models.CharField(max_length=32)
    authority_revision = models.PositiveBigIntegerField()
    evidence_ids = models.JSONField(default=list, blank=True)
    previous_hash = models.CharField(max_length=64, blank=True)
    content_hash = models.CharField(max_length=64)

    class Meta:
        constraints: ClassVar = [
            models.UniqueConstraint(
                fields=("tenant", "sequence"), name="access_unique_event_sequence"
            )
        ]

    def __str__(self):
        return "AccessDecisionRecord"
