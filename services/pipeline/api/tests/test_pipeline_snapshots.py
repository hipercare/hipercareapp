from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock
from uuid import uuid4

import pytest
from ehrfire_client import Client, ClientError, TransportResponse
from hipercare.pipelines.snapshots import SnapshotContext, capture_references
from pipeline_sdk import digest


def boundary():
    tenant, delegation, job = uuid4(), uuid4(), uuid4()
    request = {
        "schema_version": "1.0.0",
        "patient_id": "synthetic-patient",
        "categories": ["demographics"],
        "resources": [
            {"resource_type": "Patient", "logical_id": "synthetic-patient", "version": 1}
        ],
    }
    bundle = {
        "resourceType": "Bundle",
        "type": "collection",
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": "synthetic-patient",
                    "meta": {"versionId": "1"},
                    "name": [{"text": "INVENTED private content must not be retained"}],
                }
            }
        ],
    }
    response = {
        "schema_version": "1.0.0",
        "snapshot_id": str(uuid4()),
        "tenant_id": str(tenant),
        "purpose": "synthetic-demo",
        "correlation_id": str(uuid4()),
        "captured_at": datetime.now(UTC).isoformat(),
        "clinical_approved": False,
        "bundle": bundle,
        "content_hash": digest(bundle),
        "versions": [{**request["resources"][0], "content_hash": "a" * 64}],
        "authority": {
            "workload_id": "synthetic-test",
            "delegation_id": str(delegation),
            "decisions": [
                {
                    "decision_id": str(uuid4()),
                    "policy_version": "synthetic/1",
                    "authority_revision": "1",
                }
            ],
        },
    }
    transport = Mock()
    transport.request.return_value = TransportResponse(
        200, response, {"Content-Type": "application/json", "Cache-Control": "no-store"}
    )
    context = SnapshotContext(
        tenant,
        "1",
        delegation,
        "synthetic-demo",
        datetime.now(UTC) + timedelta(seconds=20),
        Client(transport, str(tenant)),
    )
    resolver = Mock()
    resolver.resolve.return_value = context
    kwargs = {
        "resolver": resolver,
        "job_id": job,
        "tenant_id": tenant,
        "actor_id": "1",
        "request": request,
    }
    return kwargs, context, response, transport


def test_snapshot_retains_references_not_content_and_resolves_again_for_retry():
    kwargs, context, response, transport = boundary()
    references = capture_references(**kwargs)
    assert references.requesting_actor_id == "1"
    assert references.delegation_id == context.delegation_id
    assert references.content_hash == response["content_hash"]
    assert "INVENTED" not in str(asdict(references))
    assert "bundle" not in asdict(references)
    assert references.versions[0] == ("Patient", "synthetic-patient", 1, "a" * 64)
    capture_references(**kwargs)
    assert kwargs["resolver"].resolve.call_count == 2
    assert transport.request.call_count == 2
    kwargs["resolver"].resolve.side_effect = PermissionError("revoked")
    with pytest.raises(PermissionError):
        capture_references(**kwargs)
    assert transport.request.call_count == 2


@pytest.mark.parametrize("failure", ["tenant", "actor", "purpose", "expiry", "excessive_expiry"])
def test_snapshot_context_cannot_be_reused_for_another_actor_tenant_or_time(failure):
    kwargs, context, _, transport = boundary()
    changes = {
        "tenant": {"tenant_id": uuid4()},
        "actor": {"requesting_actor_id": "other"},
        "purpose": {"purpose": "clinical"},
        "expiry": {"expires_at": datetime.now(UTC) - timedelta(seconds=1)},
        "excessive_expiry": {"expires_at": datetime.now(UTC) + timedelta(hours=1)},
    }
    kwargs["resolver"].resolve.return_value = replace(context, **changes[failure])
    with pytest.raises(ValueError, match="snapshot_context_denied"):
        capture_references(**kwargs)
    transport.request.assert_not_called()


@pytest.mark.parametrize("failure", ["delegation", "freshness", "policy", "hash", "denied"])
def test_snapshot_response_denial_or_stale_authority_is_not_a_draft(failure):
    kwargs, _, response, transport = boundary()
    if failure == "delegation":
        response["authority"]["delegation_id"] = str(uuid4())
    if failure == "freshness":
        response["captured_at"] = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    if failure == "policy":
        response["purpose"] = "wrong-purpose"
    if failure == "hash":
        response["content_hash"] = "b" * 64
    if failure == "denied":
        transport.request.return_value = TransportResponse(403, {"private": "secret"}, {})
    with pytest.raises((ValueError, ClientError)):
        capture_references(**kwargs)
