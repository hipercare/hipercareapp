"""Tamper-evident local records; independent checkpoints/runtime roles still required."""

from ehrfire_core.authorization.enforcement import AccessDenied

from . import models as m
from .policy import digest


def grant_body(row):
    return dict(
        id=str(row.pk),
        created_at=row.created_at,
        schema_version=row.schema_version,
        tenant_id=str(row.tenant_id),
        grant_id=str(row.grant_id),
        actor_id=str(row.actor_id),
        number=row.number,
        state=row.state,
        actions=row.actions,
        binding_ids=row.binding_ids,
        purpose=row.purpose,
        expires_at=row.expires_at,
        evidence_id=row.evidence_id,
        previous_hash=row.previous_hash,
    )


def verify_grant(grant):
    rows = list(grant.versions.order_by("number")[:101])
    if not rows or len(rows) > 100:
        raise AccessDenied()
    previous = ""
    for number, row in enumerate(rows, 1):
        if (
            row.number != number
            or row.previous_hash != previous
            or row.tenant_id != grant.tenant_id
            or row.content_hash != digest(grant_body(row))
        ):
            raise AccessDenied()
        previous = row.content_hash
    return rows[-1]


def verify_events(tenant):
    previous = ""
    sequence = 0
    for row in m.AccessDecisionRecord.objects.filter(tenant=tenant).order_by("sequence").iterator():
        sequence += 1
        body = dict(
            id=str(row.pk),
            created_at=row.created_at,
            schema_version=row.schema_version,
            tenant_id=str(row.tenant_id),
            sequence=row.sequence,
            correlation_id=str(row.correlation_id),
            principal_id=str(row.principal_id) if row.principal_id else None,
            action=row.action,
            resource_type=row.resource_type,
            permit=row.permit,
            reason_code=row.reason_code,
            authority_revision=row.authority_revision,
            evidence_ids=row.evidence_ids,
            previous_hash=row.previous_hash,
        )
        if (
            row.sequence != sequence
            or row.previous_hash != previous
            or row.content_hash != digest(body)
        ):
            raise AccessDenied()
        previous = row.content_hash
    state = m.AuthorityState.objects.filter(tenant=tenant).first()
    if state is None or state.event_sequence != sequence:
        raise AccessDenied()
    return previous
