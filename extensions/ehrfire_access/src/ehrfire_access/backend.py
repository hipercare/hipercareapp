"""Fail-closed synthetic read engine. No production or role-only permit path."""

from datetime import timedelta

from django.utils import timezone
from ehrfire_core.authorization import AuthorizationDecision, QueryConstraint
from ehrfire_core.authorization.enforcement import AccessDenied, validate_request
from ehrfire_core.tenancy.models import Tenant, TenantMembership


def selection(tenant, request):
    from . import models as m
    from .integrity import verify_grant
    from .services import enabled, live, patient_link, selected_pack

    enabled()
    validate_request(request)
    policy, pack = selected_pack(tenant)
    if request.action.value not in pack.actions or request.resource_type not in pack.resource_types:
        raise AccessDenied()
    if not TenantMembership.objects.filter(
        tenant=tenant,
        tenant__is_active=True,
        user_id=request.principal.subject,
        user__is_active=True,
        is_active=True,
    ).exists():
        raise AccessDenied()
    actor = live(m.Principal, tenant).filter(subject=request.principal.subject).first()
    if actor is None:
        raise AccessDenied()
    roles = list(live(m.RoleAssignment, tenant).filter(principal=actor)[:101])
    if not roles or len(roles) > 100:
        raise AccessDenied()
    evidence = [policy.pk, actor.pk]
    ids = set()
    if actor.kind == "patient":
        link = patient_link(tenant, actor)
        evidence.append(link.pk)
        ids.update(
            m.ResourceBinding.objects.filter(
                tenant=tenant,
                patient_id=link.logical_id,
                resource_type=request.resource_type,
                classification="synthetic-only",
            ).values_list("pk", flat=True)[:101]
        )
    elif actor.kind == "practitioner":
        if (
            not live(m.PrincipalLink, tenant)
            .filter(principal=actor, resource_type="Practitioner")
            .exists()
        ):
            raise AccessDenied()
        orgs = []
        for role in roles:
            if (
                role.organization_id
                and live(m.Principal, tenant)
                .filter(pk=role.organization_id, kind="organization")
                .exists()
            ):
                if (
                    live(m.PrincipalLink, tenant)
                    .filter(
                        principal=actor,
                        resource_type="PractitionerRole",
                        organization_id=role.organization_id,
                    )
                    .exists()
                    and live(m.PrincipalLink, tenant)
                    .filter(principal_id=role.organization_id, resource_type="Organization")
                    .exists()
                ):
                    orgs.append(role.organization_id)
        grants = list(
            m.AccessGrant.objects.filter(
                tenant=tenant, grantee_id__in=[actor.pk, *orgs]
            ).select_related("grantor", "grantee")[:101]
        )
        if len(grants) > 100:
            raise AccessDenied()
        for grant in grants:
            version = verify_grant(grant)
            if (
                version is None
                or version.state != "active"
                or version.expires_at <= timezone.now()
                or version.purpose != request.purpose
                or request.action.value not in version.actions
            ):
                continue
            try:
                link = patient_link(tenant, grant.grantor)
            except AccessDenied:
                continue
            organization = grant.grantee_id if grant.grantee.kind == "organization" else None
            if not any(role.organization_id == organization for role in roles):
                continue
            relationship = (
                live(m.CareRelationship, tenant)
                .filter(principal=actor, patient=grant.grantor, organization_id=organization)
                .first()
            )
            if relationship is None:
                continue
            rows = m.ResourceBinding.objects.filter(
                tenant=tenant,
                pk__in=version.binding_ids,
                patient_id=link.logical_id,
                resource_type=request.resource_type,
                classification="synthetic-only",
            )
            ids.update(rows.values_list("pk", flat=True))
            evidence.extend((grant.pk, version.pk, relationship.pk))
    else:
        # Service/representative/emergency/legal authority has no fallback permit.
        raise AccessDenied()
    if not ids or len(ids) > 100:
        raise AccessDenied()
    bindings = list(m.ResourceBinding.objects.filter(tenant=tenant, pk__in=ids).order_by("id"))
    if request.logical_id is not None:
        bindings = [row for row in bindings if row.logical_id == request.logical_id]
    if request.version is not None:
        bindings = [row for row in bindings if row.version == request.version]
    if not bindings:
        raise AccessDenied()
    return (
        actor,
        policy,
        QueryConstraint(
            tenant.pk,
            request.resource_type,
            tuple(sorted({row.logical_id for row in bindings})),
            version_ids=tuple(row.resource_version_id for row in bindings),
        ),
        evidence,
    )


class AccessBackend:
    def evaluate(self, request):
        denied = AuthorizationDecision(request=request, policy_version="unconfigured/1")
        try:
            from .services import enabled, locked, record

            enabled()
            tenant = Tenant.objects.get(pk=request.tenant_id, is_active=True)
            with locked(tenant) as state:
                try:
                    actor, policy, constraint, evidence = selection(tenant, request)
                except Exception:
                    record(
                        tenant,
                        state,
                        action=request.action.value,
                        correlation_id=request.correlation_id,
                        resource_type=request.resource_type,
                    )
                    return denied
                event = record(
                    tenant,
                    state,
                    action=request.action.value,
                    principal_id=actor.pk,
                    permit=True,
                    reason="synthetic-permit",
                    correlation_id=request.correlation_id,
                    resource_type=request.resource_type,
                    evidence=evidence,
                )
                return AuthorizationDecision(
                    request=request,
                    permit=True,
                    constraint=constraint,
                    policy_version=f"{policy.pack_key}/{policy.pack_version}",
                    authority_revision=str(state.revision),
                    reason_code="synthetic-permit",
                    decision_id=event.pk,
                    expires_at=request.evaluated_at + timedelta(seconds=10),
                )
        except Exception:
            return denied

    def is_current(self, decision):
        try:
            from .services import locked

            if (
                not decision.permit
                or decision.expires_at is None
                or decision.expires_at <= timezone.now()
            ):
                return False
            tenant = Tenant.objects.get(pk=decision.request.tenant_id, is_active=True)
            with locked(tenant) as state:
                if str(state.revision) != decision.authority_revision:
                    return False
                _, policy, constraint, _ = selection(tenant, decision.request)
                return (
                    constraint == decision.constraint
                    and f"{policy.pack_key}/{policy.pack_version}" == decision.policy_version
                )
        except Exception:
            return False
