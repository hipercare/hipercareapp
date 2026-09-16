"""Trusted composition/proofing entry points, not remotely callable authority APIs.

Provisioning requires a reviewed verifier/operator boundary; none is shipped.
Only synthetic read governance is implemented. No raw Consent compiler, clinical
write, identity provider or public grant endpoint is implied by these functions.
"""

from contextlib import contextmanager
from datetime import timedelta
from uuid import UUID, uuid4

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from ehrfire_core.authorization import Action
from ehrfire_core.authorization.enforcement import AccessDenied
from ehrfire_core.evidence import read_version_evidence
from ehrfire_core.tenancy.models import Tenant, TenantMembership

from . import models as m
from .integrity import verify_grant
from .policy import PolicyPack, digest

FACTS = (
    m.Principal,
    m.PrincipalLink,
    m.RoleAssignment,
    m.CareRelationship,
    m.PolicySet,
    m.LegalAuthority,
    m.BreakGlassSession,
)


def enabled():
    if getattr(settings, "EHRFIRE_ACCESS_SYNTHETIC_ENABLED", False) is not True or getattr(
        settings, "APP_ENV", "production"
    ) not in {"development", "test"}:
        raise AccessDenied()


@contextmanager
def locked(tenant):
    enabled()
    with transaction.atomic():
        # Same first lock as the chart repository; never acquire in reverse order.
        if not Tenant.objects.select_for_update().filter(pk=tenant.pk, is_active=True).exists():
            raise AccessDenied()
        state, _ = m.AuthorityState.objects.get_or_create(tenant=tenant)
        token = m.writing.set(True)
        try:
            yield state
        finally:
            m.writing.reset(token)


def live(model, tenant):
    query = model.objects.filter(tenant=tenant, schema_version="1.0.0").exclude(
        pk__in=m.Revocation.objects.filter(tenant=tenant).values("target_id")
    )
    if any(field.name == "expires_at" for field in model._meta.fields):
        query = query.filter(expires_at__gt=timezone.now())
    return query


def principal(tenant, value):
    result = live(m.Principal, tenant).filter(pk=value.pk).first()
    if result is None:
        raise AccessDenied()
    if result.kind != "organization" and (
        not result.subject
        or not TenantMembership.objects.filter(
            tenant=tenant, user_id=result.subject, is_active=True, user__is_active=True
        ).exists()
    ):
        raise AccessDenied()
    return result


def selected_pack(tenant):
    state = m.AuthorityState.objects.filter(tenant=tenant).first()
    row = m.PolicySet.objects.filter(
        tenant=tenant, schema_version="1.0.0", pk=state.policy_id if state else None
    ).first()
    if row is None or m.Revocation.objects.filter(tenant=tenant, target_id=row.pk).exists():
        raise AccessDenied()
    packs = getattr(settings, "EHRFIRE_ACCESS_POLICY_PACKS", {})
    pack = packs.get((row.pack_key, row.pack_version))
    if type(pack) is not PolicyPack or pack.content_hash != row.pack_hash:
        raise AccessDenied()
    return row, pack


def record(
    tenant,
    state,
    *,
    action,
    principal_id=None,
    permit=False,
    reason="not-permitted",
    correlation_id=None,
    resource_type="",
    evidence=(),
):
    state.refresh_from_db(fields=["revision", "event_sequence"])
    previous = m.AccessDecisionRecord.objects.filter(tenant=tenant).order_by("-sequence").first()
    state.event_sequence += 1
    state.save(update_fields=["event_sequence"])
    body = dict(
        id=str(uuid4()),
        created_at=timezone.now(),
        schema_version="1.0.0",
        tenant_id=str(tenant.pk),
        sequence=state.event_sequence,
        correlation_id=str(correlation_id or uuid4()),
        principal_id=str(principal_id) if principal_id else None,
        action=action,
        resource_type=resource_type,
        permit=permit,
        reason_code=reason,
        authority_revision=state.revision,
        evidence_ids=[str(value) for value in evidence],
        previous_hash=previous.content_hash if previous else "",
    )
    return m.AccessDecisionRecord.objects.create(**body, content_hash=digest(body))


def changed(tenant, state, fact, actor=None):
    state.refresh_from_db(fields=["revision", "event_sequence"])
    state.revision += 1
    state.save(update_fields=["revision"])
    record(
        tenant,
        state,
        action="authority-change",
        principal_id=getattr(actor, "pk", None),
        permit=True,
        reason="synthetic-change",
        evidence=(fact.pk,),
    )
    return fact


def provision(tenant, model, **fields):
    """Trusted proofing/operator adapter only; never deserialize model/fields from HTTP."""
    if model not in FACTS:
        raise AccessDenied()
    with locked(tenant) as state:
        for value in fields.values():
            if isinstance(value, m.Fact) and value.tenant_id != tenant.pk:
                raise AccessDenied()
        if any(
            key.endswith("_id") and key not in {"evidence_id", "logical_id", "resource_version_id"}
            for key in fields
        ):
            raise AccessDenied()  # Related authority must be tenant-checked objects.
        if "expires_at" in fields and not timezone.now() < fields[
            "expires_at"
        ] <= timezone.now() + timedelta(days=1):
            raise AccessDenied()
        if model is m.PolicySet:
            pack = getattr(settings, "EHRFIRE_ACCESS_POLICY_PACKS", {}).get(
                (fields.get("pack_key"), fields.get("pack_version"))
            )
            if type(pack) is not PolicyPack or fields.get("pack_hash") != pack.content_hash:
                raise AccessDenied()
        fact = model.objects.create(tenant=tenant, **fields)
        if model is m.PolicySet:
            state.policy = fact
            state.save(update_fields=["policy"])
        return changed(tenant, state, fact)


def revoke_fact(tenant, fact, *, evidence_id):
    if type(fact) not in FACTS or fact.tenant_id != tenant.pk:
        raise AccessDenied()
    with locked(tenant) as state:
        if m.Revocation.objects.filter(tenant=tenant, target_id=fact.pk).exists():
            return
        changed(
            tenant,
            state,
            m.Revocation.objects.create(tenant=tenant, target_id=fact.pk, evidence_id=evidence_id),
        )


def bind_resource(*, tenant, authorization):
    """Admit an exact, already-authorized synthetic version; no chart ORM import."""
    with locked(tenant) as state:
        if authorization.action is not Action.VREAD:
            raise AccessDenied()
        stored = read_version_evidence(tenant=tenant, authorization=authorization)
        if (
            stored.deleted
            or stored.labeled
            or not stored.synthetic
            or not stored.patient_id
            or stored.resource_type not in {"Patient", "Encounter", "Observation"}
        ):
            raise AccessDenied()

        existing = m.ResourceBinding.objects.filter(
            tenant=tenant, resource_version_id=stored.version_id
        ).first()
        if existing:
            return existing
        return changed(
            tenant,
            state,
            m.ResourceBinding.objects.create(
                tenant=tenant,
                resource_type=stored.resource_type,
                logical_id=stored.logical_id,
                version=stored.version,
                resource_version_id=stored.version_id,
                content_hash=stored.content_hash,
                patient_id=stored.patient_id,
            ),
        )


def patient_link(tenant, actor):
    actor = principal(tenant, actor)
    if actor.kind != "patient":
        raise AccessDenied()
    rows = list(live(m.PrincipalLink, tenant).filter(principal=actor, resource_type="Patient")[:2])
    if len(rows) != 1:
        raise AccessDenied()
    return rows[0]


def terms(tenant, grantor, actions, binding_ids, expiry):
    _, pack = selected_pack(tenant)
    link = patient_link(tenant, grantor)
    if (
        type(actions) not in (list, tuple)
        or not actions
        or len(actions) != len(set(actions))
        or not set(actions) <= set(pack.actions)
        or type(binding_ids) not in (list, tuple)
        or not 1 <= len(binding_ids) <= 20
        or len(set(binding_ids)) != len(binding_ids)
        or not timezone.now() < expiry <= timezone.now() + timedelta(seconds=pack.max_grant_seconds)
    ):
        raise AccessDenied()
    ids = [UUID(str(value)) for value in binding_ids]
    bindings = list(
        m.ResourceBinding.objects.filter(
            tenant=tenant,
            pk__in=ids,
            patient_id=link.logical_id,
            classification="synthetic-only",
            resource_type__in=pack.resource_types,
        )
    )
    if len(bindings) != len(ids):
        raise AccessDenied()
    return sorted(actions), sorted(str(value) for value in ids)


def grant_version(
    tenant, grant, actor, state, *, actions, binding_ids, expires_at, evidence_id, previous=None
):
    body = dict(
        id=str(uuid4()),
        created_at=timezone.now(),
        schema_version="1.0.0",
        tenant_id=str(tenant.pk),
        grant_id=str(grant.pk),
        actor_id=str(actor.pk),
        number=previous.number + 1 if previous else 1,
        state=state,
        actions=actions,
        binding_ids=binding_ids,
        purpose="synthetic-demo",
        expires_at=expires_at,
        evidence_id=evidence_id,
        previous_hash=previous.content_hash if previous else "",
    )
    return m.AccessGrantVersion.objects.create(**body, content_hash=digest(body))


def create_grant(*, tenant, actor, grantee, actions, binding_ids, expires_at, evidence_id):
    with locked(tenant) as state:
        actor, grantee = principal(tenant, actor), principal(tenant, grantee)
        if grantee.kind not in {"practitioner", "organization"}:
            raise AccessDenied()
        actions, ids = terms(tenant, actor, actions, binding_ids, expires_at)
        grant = m.AccessGrant.objects.create(tenant=tenant, grantor=actor, grantee=grantee)
        version = grant_version(
            tenant,
            grant,
            actor,
            "pending",
            actions=actions,
            binding_ids=ids,
            expires_at=expires_at,
            evidence_id=evidence_id,
        )
        changed(tenant, state, version, actor)
        return grant


def recipient(tenant, actor, grantee):
    if actor.pk == grantee.pk and actor.kind == "practitioner":
        return True
    return (
        grantee.kind == "organization"
        and actor.kind == "practitioner"
        and live(m.RoleAssignment, tenant)
        .filter(principal=actor, organization=grantee, role="organization-delegate")
        .exists()
        and live(m.PrincipalLink, tenant)
        .filter(principal=actor, resource_type="PractitionerRole", organization=grantee)
        .exists()
    )


def transition_grant(
    *,
    tenant,
    actor,
    grant_id,
    expected_version,
    operation,
    evidence_id,
    actions=None,
    binding_ids=None,
    expires_at=None,
):
    with locked(tenant) as state:
        actor = principal(tenant, actor)
        grant = m.AccessGrant.objects.filter(tenant=tenant, pk=grant_id).first()
        if grant is None:
            raise AccessDenied()
        before = verify_grant(grant)
        if before is None or before.number != expected_version or before.state == "revoked":
            raise AccessDenied()
        state_name = before.state
        if operation == "accept":
            if before.state != "pending" or not recipient(
                tenant, actor, principal(tenant, grant.grantee)
            ):
                raise AccessDenied()
            terms(tenant, grant.grantor, before.actions, before.binding_ids, before.expires_at)
            state_name = "active"
        elif operation == "narrow":
            if actor.pk != grant.grantor_id:
                raise AccessDenied()
            actions, binding_ids = terms(tenant, actor, actions, binding_ids, expires_at)
            if (
                not set(actions) <= set(before.actions)
                or not set(binding_ids) <= set(before.binding_ids)
                or expires_at > before.expires_at
            ):
                raise AccessDenied()
        elif operation == "revoke":
            if actor.pk != grant.grantor_id and not recipient(tenant, actor, grant.grantee):
                raise AccessDenied()
            state_name = "revoked"
        else:
            raise AccessDenied()
        if operation != "narrow":
            actions, binding_ids, expires_at = before.actions, before.binding_ids, before.expires_at
        return changed(
            tenant,
            state,
            grant_version(
                tenant,
                grant,
                actor,
                state_name,
                actions=actions,
                binding_ids=binding_ids,
                expires_at=expires_at,
                evidence_id=evidence_id,
                previous=before,
            ),
            actor,
        )
