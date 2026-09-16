"""Reference-only adapter around the generated client; no live transport is selected.

Not used by the fixed-data demo. Every call (including retry) requires a newly
resolved, verified delegated context and a fresh EHRFire snapshot. Returned
chart content is validated in memory then discarded; this module cannot store it.
"""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Protocol
from uuid import UUID

from ehrfire_client import Client


@dataclass(frozen=True)
class SnapshotContext:
    tenant_id: UUID
    requesting_actor_id: str
    delegation_id: UUID
    purpose: str
    expires_at: datetime
    client: Client


class ContextResolver(Protocol):
    def resolve(self, *, job_id: UUID, tenant_id: UUID, actor_id: str) -> SnapshotContext: ...


@dataclass(frozen=True)
class SnapshotReferences:
    snapshot_id: UUID
    tenant_id: UUID
    requesting_actor_id: str
    delegation_id: UUID
    purpose: str
    content_hash: str
    versions: tuple[tuple[str, str, int, str], ...]
    decisions: tuple[tuple[str, str, str], ...]


def capture_references(*, resolver: ContextResolver, job_id, tenant_id, actor_id, request):
    context = resolver.resolve(job_id=job_id, tenant_id=tenant_id, actor_id=actor_id)
    now = datetime.now(UTC)
    if (
        context.tenant_id != tenant_id
        or context.requesting_actor_id != str(actor_id)
        or context.client.tenant_id != str(tenant_id)
        or context.purpose != "synthetic-demo"
        or context.expires_at.utcoffset() is None
        or not now < context.expires_at <= now + timedelta(seconds=30)
    ):
        raise ValueError("snapshot_context_denied")
    response = context.client.create_snapshot(request)
    authority = response["authority"]
    captured = datetime.fromisoformat(response["captured_at"])
    if (
        response["purpose"] != context.purpose
        or authority["delegation_id"] != str(context.delegation_id)
        or not authority["decisions"]
        or context.expires_at <= datetime.now(UTC)
        or captured.utcoffset() is None
        or not now - timedelta(seconds=30) <= captured <= datetime.now(UTC)
    ):
        raise ValueError("snapshot_evidence_denied")
    return SnapshotReferences(
        UUID(response["snapshot_id"]),
        tenant_id,
        str(actor_id),
        context.delegation_id,
        context.purpose,
        response["content_hash"],
        tuple(
            (ref["resource_type"], ref["logical_id"], ref["version"], ref["content_hash"])
            for ref in response["versions"]
        ),
        tuple(
            (ref["decision_id"], ref["policy_version"], ref["authority_revision"])
            for ref in authority["decisions"]
        ),
    )
