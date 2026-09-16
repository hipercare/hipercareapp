"""Synthetic evidence only. No test issuer or identity attestation is shipped."""

from datetime import timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from ehrfire_access import models as m
from ehrfire_access import services as governance
from ehrfire_access.backend import AccessBackend
from ehrfire_access.policy import PolicyPack
from ehrfire_core.authorization import (
    Action,
    AuthorizationDecision,
    AuthorizationRequest,
    Principal,
    QueryConstraint,
)
from ehrfire_core.authorization.enforcement import AccessDenied
from ehrfire_core.fhir_store import services
from ehrfire_core.tenancy.models import Tenant, TenantMembership
from ehrfire_core.transactions import atomic_repository

pytestmark = pytest.mark.django_db


class SeedBackend:
    def evaluate(self, request):
        return AuthorizationDecision(
            request=request,
            permit=True,
            constraint=QueryConstraint(request.tenant_id, request.resource_type),
            expires_at=request.evaluated_at + timedelta(seconds=30),
        )

    def is_current(self, decision):
        return True


@pytest.fixture
def demo(settings):
    settings.EHRFIRE_ACCESS_SYNTHETIC_ENABLED = True
    pack = PolicyPack("synthetic-test", "1.0.0")
    settings.EHRFIRE_ACCESS_POLICY_PACKS = {(pack.key, pack.version): pack}
    settings.EHRFIRE_AUTHORIZATION_BACKEND = "test_engine.SeedBackend"
    tenant = Tenant.objects.create(slug="synthetic-governance", name="Synthetic")
    expiry = timezone.now() + timedelta(hours=1)
    users = [
        get_user_model().objects.create_user(username=name)
        for name in ("seed", "patient", "practitioner")
    ]
    for user in users:
        TenantMembership.objects.create(tenant=tenant, user=user, role="clinician")

    def auth(user, action=Action.READ, kind="Patient", logical_id="patient-a", version=None):
        return AuthorizationRequest(
            Principal(str(user.pk)), tenant.pk, action, kind, logical_id, version
        )

    bindings = []
    for name in ("patient-a", "patient-b"):
        services.create_resource(
            tenant=tenant,
            resource_type="Patient",
            idempotency_key=name,
            payload={
                "resourceType": "Patient",
                "id": name,
                "meta": {"tag": [{"system": "urn:ehrfire:data-class", "code": "synthetic"}]},
            },
            authorization=auth(users[0], Action.CREATE, logical_id=name),
        )
        bindings.append(
            governance.bind_resource(
                tenant=tenant,
                authorization=auth(users[0], Action.VREAD, logical_id=name, version=1),
            )
        )
    policy = governance.provision(
        tenant,
        m.PolicySet,
        pack_key=pack.key,
        pack_version=pack.version,
        pack_hash=pack.content_hash,
        evidence_id=uuid4(),
    )
    principals = []
    for user, kind in zip(users[1:], ("patient", "practitioner"), strict=True):
        actor = governance.provision(
            tenant,
            m.Principal,
            subject=str(user.pk),
            kind=kind,
            evidence_id=uuid4(),
            expires_at=expiry,
        )
        governance.provision(
            tenant,
            m.PrincipalLink,
            principal=actor,
            resource_type="Patient" if kind == "patient" else "Practitioner",
            logical_id="patient-a" if kind == "patient" else "synthetic-practitioner",
            resource_version_id=uuid4(),
            evidence_id=uuid4(),
            expires_at=expiry,
        )
        governance.provision(
            tenant, m.RoleAssignment, principal=actor, role="reader", expires_at=expiry
        )
        principals.append(actor)
    patient, practitioner = principals
    relationship = governance.provision(
        tenant,
        m.CareRelationship,
        principal=practitioner,
        patient=patient,
        evidence_id=uuid4(),
        expires_at=expiry,
    )

    def grant(grantee=practitioner):
        row = governance.create_grant(
            tenant=tenant,
            actor=patient,
            grantee=grantee,
            actions=["read", "vread", "history", "search"],
            binding_ids=[bindings[0].pk],
            expires_at=expiry,
            evidence_id=uuid4(),
        )
        governance.transition_grant(
            tenant=tenant,
            actor=practitioner,
            grant_id=row.pk,
            expected_version=1,
            operation="accept",
            evidence_id=uuid4(),
        )
        return row

    settings.EHRFIRE_AUTHORIZATION_BACKEND = "ehrfire_access.backend.AccessBackend"
    return SimpleNamespace(
        tenant=tenant,
        expiry=expiry,
        patient=patient,
        practitioner=practitioner,
        users=users,
        auth=auth,
        bindings=bindings,
        grant=grant,
        relationship=relationship,
        policy=policy,
    )


def read(demo, user):
    return services.read_resource(
        tenant=demo.tenant,
        resource_type="Patient",
        logical_id="patient-a",
        authorization=demo.auth(user),
    )


def test_roles_alone_deny_and_grant_acceptance_enables_only_bound_versions(demo):
    with pytest.raises(AccessDenied):
        read(demo, demo.users[2])
    grant = demo.grant()
    assert read(demo, demo.users[2]).pk == demo.bindings[0].resource_version_id
    assert list(grant.versions.order_by("number").values_list("state", flat=True)) == [
        "pending",
        "active",
    ]
    assert read(demo, demo.users[1]).pk == demo.bindings[0].resource_version_id


def test_search_filters_in_sql_before_limit_and_never_fetches_hidden_payload(demo):
    demo.grant()
    with CaptureQueriesContext(connection) as captured:
        found = services.search_resources(
            tenant=demo.tenant,
            resource_type="Patient",
            parameters={},
            limit=1,
            authorization=demo.auth(demo.users[2], Action.SEARCH, logical_id=None),
        )
    assert [row.resource.logical_id for row in found] == ["patient-a"]
    queries = [
        row["sql"]
        for row in captured
        if 'FROM "emrfire_fhir_store_fhirresourceversion"' in row["sql"] and "LIMIT 1" in row["sql"]
    ]
    assert any('"id" IN' in query and '"logical_id" IN' in query for query in queries)
    assert all(str(demo.bindings[1].resource_version_id) not in query for query in queries)


def test_revocation_invalidates_decision_and_retry_but_preserves_patient_self_read(demo):
    grant = demo.grant()
    backend = AccessBackend()
    decision = backend.evaluate(demo.auth(demo.users[2]))
    assert decision.permit and backend.is_current(decision)
    governance.transition_grant(
        tenant=demo.tenant,
        actor=demo.patient,
        grant_id=grant.pk,
        expected_version=2,
        operation="revoke",
        evidence_id=uuid4(),
    )
    assert not backend.is_current(decision)
    for _ in range(2):
        with pytest.raises(AccessDenied):
            read(demo, demo.users[2])
    assert read(demo, demo.users[1]).version == 1


@pytest.mark.parametrize(
    "failure",
    [
        "relationship",
        "principal",
        "membership",
        "link",
        "role",
        "policy",
        "pack",
        "production",
        "purpose",
    ],
)
def test_authority_changes_fail_closed(demo, settings, failure):
    demo.grant()
    backend = AccessBackend()
    request = demo.auth(demo.users[2])
    decision = backend.evaluate(request)
    assert decision.permit
    if failure in {"relationship", "principal", "policy"}:
        target = {
            "relationship": demo.relationship,
            "principal": demo.practitioner,
            "policy": demo.policy,
        }[failure]
        governance.revoke_fact(demo.tenant, target, evidence_id=uuid4())
    elif failure in {"link", "role"}:
        model = m.PrincipalLink if failure == "link" else m.RoleAssignment
        governance.revoke_fact(
            demo.tenant, model.objects.get(principal=demo.practitioner), evidence_id=uuid4()
        )
    elif failure == "membership":
        TenantMembership.objects.filter(tenant=demo.tenant, user=demo.users[2]).update(
            is_active=False
        )
    elif failure == "pack":
        settings.EHRFIRE_ACCESS_POLICY_PACKS = {}
    elif failure == "production":
        settings.APP_ENV = "production"
    else:
        from dataclasses import replace

        request = replace(request, purpose="treatment")
    if failure != "purpose":
        assert not backend.is_current(decision)
    assert not backend.evaluate(request).permit


def test_new_version_does_not_inherit_old_version_permission(demo, settings):
    demo.grant()
    settings.EHRFIRE_AUTHORIZATION_BACKEND = "test_engine.SeedBackend"
    services.update_resource(
        tenant=demo.tenant,
        resource_type="Patient",
        logical_id="patient-a",
        payload={"resourceType": "Patient", "id": "patient-a", "active": False},
        expected_version=1,
        authorization=demo.auth(demo.users[0], Action.UPDATE),
    )
    settings.EHRFIRE_AUTHORIZATION_BACKEND = "ehrfire_access.backend.AccessBackend"
    with pytest.raises(services.ResourceNotFound):
        read(demo, demo.users[2])
    result = services.resource_history(
        tenant=demo.tenant,
        resource_type="Patient",
        logical_id="patient-a",
        authorization=demo.auth(demo.users[2], Action.HISTORY),
    )
    assert [row.version for row in result] == [1]


def test_grants_cannot_expand_delegate_or_cross_patient_scope(demo):
    with pytest.raises(AccessDenied):
        governance.create_grant(
            tenant=demo.tenant,
            actor=demo.patient,
            grantee=demo.practitioner,
            actions=["read"],
            binding_ids=[demo.bindings[1].pk],
            expires_at=demo.expiry,
            evidence_id=uuid4(),
        )
    grant = demo.grant()
    for changes in (
        {"actions": ["update"]},
        {"binding_ids": [demo.bindings[1].pk]},
        {"expires_at": demo.expiry + timedelta(minutes=1)},
    ):
        args = dict(actions=["read"], binding_ids=[demo.bindings[0].pk], expires_at=demo.expiry)
        with pytest.raises(AccessDenied):
            governance.transition_grant(
                tenant=demo.tenant,
                actor=demo.patient,
                grant_id=grant.pk,
                expected_version=2,
                operation="narrow",
                evidence_id=uuid4(),
                **(args | changes),
            )
    narrowed = governance.transition_grant(
        tenant=demo.tenant,
        actor=demo.patient,
        grant_id=grant.pk,
        expected_version=2,
        operation="narrow",
        evidence_id=uuid4(),
        actions=["read"],
        binding_ids=[demo.bindings[0].pk],
        expires_at=demo.expiry,
    )
    assert narrowed.number == 3 and narrowed.actions == ["read"]
    with pytest.raises(AccessDenied):
        governance.transition_grant(
            tenant=demo.tenant,
            actor=demo.patient,
            grant_id=grant.pk,
            expected_version=2,
            operation="revoke",
            evidence_id=uuid4(),
        )


def test_all_mutations_and_nonimplemented_roles_deny(demo):
    demo.grant()
    for action in (Action.CREATE, Action.UPDATE, Action.DELETE):
        assert not AccessBackend().evaluate(demo.auth(demo.users[2], action)).permit
    for kind in ("representative", "service", "organization"):
        assert not AccessBackend().evaluate(demo.auth(demo.users[0])).permit
        actor = governance.provision(
            demo.tenant, m.Principal, kind=kind, evidence_id=uuid4(), expires_at=demo.expiry
        )
        with pytest.raises(AccessDenied):
            governance.patient_link(demo.tenant, actor)


def test_facts_are_immutable_and_failed_commands_roll_back(demo):
    before = m.AuthorityState.objects.get(tenant=demo.tenant).revision
    with pytest.raises(ValueError):
        demo.patient.save()
    with pytest.raises(ValueError):
        m.Principal.objects.filter(pk=demo.patient.pk).update(kind="organization")
    with pytest.raises(ValueError):
        m.Principal.objects.all().delete()
    with pytest.raises(AccessDenied):
        governance.create_grant(
            tenant=demo.tenant,
            actor=demo.patient,
            grantee=demo.practitioner,
            actions=["read"],
            binding_ids=[demo.bindings[0].pk],
            expires_at=timezone.now(),
            evidence_id=uuid4(),
        )
    assert m.AuthorityState.objects.get(tenant=demo.tenant).revision == before
    assert not m.AccessGrant.objects.exists()


def test_group_rechecks_extension_authority_before_commit(demo):
    grant = demo.grant()
    before = m.AccessDecisionRecord.objects.count()
    with pytest.raises(AccessDenied), atomic_repository():
        read(demo, demo.users[2])
        governance.transition_grant(
            tenant=demo.tenant,
            actor=demo.patient,
            grant_id=grant.pk,
            expected_version=2,
            operation="revoke",
            evidence_id=uuid4(),
        )
    assert grant.versions.count() == 2  # Entire synthetic transaction rolled back.
    assert m.AccessDecisionRecord.objects.count() == before


def test_organization_grant_intersects_verified_role_and_assignment(demo):
    organization = governance.provision(
        demo.tenant, m.Principal, kind="organization", evidence_id=uuid4(), expires_at=demo.expiry
    )
    for actor, kind, org in (
        (organization, "Organization", None),
        (demo.practitioner, "PractitionerRole", organization),
    ):
        governance.provision(
            demo.tenant,
            m.PrincipalLink,
            principal=actor,
            resource_type=kind,
            logical_id="synthetic",
            resource_version_id=uuid4(),
            evidence_id=uuid4(),
            organization=org,
            expires_at=demo.expiry,
        )
    role = governance.provision(
        demo.tenant,
        m.RoleAssignment,
        principal=demo.practitioner,
        role="organization-delegate",
        organization=organization,
        expires_at=demo.expiry,
    )
    demo.grant(organization)
    # A direct practitioner relationship is not an organization assignment.
    with pytest.raises(AccessDenied):
        read(demo, demo.users[2])
    governance.provision(
        demo.tenant,
        m.CareRelationship,
        principal=demo.practitioner,
        patient=demo.patient,
        organization=organization,
        evidence_id=uuid4(),
        expires_at=demo.expiry,
    )
    assert read(demo, demo.users[2]).version == 1
    governance.revoke_fact(demo.tenant, role, evidence_id=uuid4())
    with pytest.raises(AccessDenied):
        read(demo, demo.users[2])


def test_cross_tenant_provisioning_and_request_are_denied(demo):
    from dataclasses import replace

    other = Tenant.objects.create(slug="other-governance", name="Synthetic Other")
    with pytest.raises(AccessDenied):
        governance.provision(
            other,
            m.RoleAssignment,
            principal=demo.practitioner,
            role="reader",
            expires_at=demo.expiry,
        )
    demo.grant()
    assert (
        not AccessBackend().evaluate(replace(demo.auth(demo.users[2]), tenant_id=other.pk)).permit
    )


def test_expired_grant_cannot_be_accepted_or_used(demo, monkeypatch):
    grant = demo.grant()
    import ehrfire_access.services as module

    future = demo.expiry + timedelta(seconds=1)
    monkeypatch.setattr(module.timezone, "now", lambda: future)
    assert not AccessBackend().evaluate(demo.auth(demo.users[2])).permit
    assert grant.versions.count() == 2


def test_representative_and_legal_emergency_evidence_never_grants_access(demo):
    for model, extras in (
        (m.LegalAuthority, {"policy_key": "unapproved"}),
        (m.BreakGlassSession, {"patient": demo.patient}),
    ):
        governance.provision(
            demo.tenant,
            model,
            principal=demo.practitioner,
            evidence_id=uuid4(),
            expires_at=demo.expiry,
            **extras,
        )
    assert not AccessBackend().evaluate(demo.auth(demo.users[2])).permit


def test_ledger_and_grant_tamper_detection(demo):
    from ehrfire_access.integrity import verify_events, verify_grant

    grant = demo.grant()
    assert verify_events(demo.tenant)
    assert verify_grant(grant).number == 2
    # In-memory forgery demonstrates hashing; no retained database is modified.
    version = grant.versions.get(number=2)
    from ehrfire_access.integrity import grant_body
    from ehrfire_access.policy import digest

    version.actions = ["delete"]
    assert digest(grant_body(version)) != version.content_hash


def test_nested_decision_recording_does_not_reuse_event_sequence(demo):
    from ehrfire_access.integrity import verify_events

    demo.grant()
    with governance.locked(demo.tenant) as state:
        read(demo, demo.users[2])
        governance.record(demo.tenant, state, action="synthetic-check")
    assert verify_events(demo.tenant)


def test_revoked_selected_policy_does_not_fall_back_to_an_older_pack(demo):
    demo.grant()
    old = demo.policy
    current = governance.provision(
        demo.tenant,
        m.PolicySet,
        pack_key=old.pack_key,
        pack_version=old.pack_version,
        pack_hash=old.pack_hash,
        evidence_id=uuid4(),
    )
    assert read(demo, demo.users[2]).version == 1
    governance.revoke_fact(demo.tenant, current, evidence_id=uuid4())
    with pytest.raises(AccessDenied):
        read(demo, demo.users[2])


def test_terminated_account_cannot_use_a_previous_governance_actor(demo):
    demo.users[1].is_active = False
    demo.users[1].save(update_fields=["is_active"])
    with pytest.raises(AccessDenied):
        demo.grant()


def test_unmarked_or_labeled_versions_are_not_admitted(demo, settings):
    settings.EHRFIRE_AUTHORIZATION_BACKEND = "test_engine.SeedBackend"
    for index, meta in enumerate(
        (
            {},
            {
                "security": [{"code": "restricted"}],
                "tag": [{"system": "urn:ehrfire:data-class", "code": "synthetic"}],
            },
        )
    ):
        logical_id = f"not-admitted-{index}"
        services.create_resource(
            tenant=demo.tenant,
            resource_type="Patient",
            idempotency_key=logical_id,
            payload={
                "resourceType": "Patient",
                "id": logical_id,
                **({"meta": meta} if meta else {}),
            },
            authorization=demo.auth(demo.users[0], Action.CREATE, logical_id=logical_id),
        )
        with pytest.raises(AccessDenied):
            governance.bind_resource(
                tenant=demo.tenant,
                authorization=demo.auth(
                    demo.users[0], Action.VREAD, logical_id=logical_id, version=1
                ),
            )


@pytest.mark.django_db(transaction=True)
def test_postgresql_immutable_facts(demo):
    if connection.vendor != "postgresql":
        pytest.skip("PostgreSQL append-only guard acceptance requires PostgreSQL")
    from django.db import DatabaseError, transaction

    with pytest.raises(DatabaseError), transaction.atomic(), connection.cursor() as cursor:
        cursor.execute(
            "UPDATE ehrfire_access_principal SET kind = %s WHERE id = %s",
            ["service", demo.patient.pk],
        )
