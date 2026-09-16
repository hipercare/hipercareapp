"""Pipeline consumes the public wire client, never chart ORM or identity grants."""

from unittest.mock import Mock
from uuid import uuid4

import pytest
from ehrfire_client import Client, ClientError, TransportResponse


def payload():
    return {
        "schema_version": "1.0.0",
        "patient_id": "synthetic-patient",
        "categories": ["observations"],
        "resources": [
            {"resource_type": "Observation", "logical_id": "synthetic-observation", "version": 1}
        ],
    }


def test_pipeline_snapshot_boundary_is_explicit_reauthorized_and_sanitized():
    transport = Mock()
    transport.request.return_value = TransportResponse(403, {"private": "SYNTHETIC sensitive"}, {})
    client = Client(transport, str(uuid4()))
    for _ in range(2):
        with pytest.raises(ClientError, match=r"^EHRFire request failed \(403\)$"):
            client.create_snapshot(payload())
    assert transport.request.call_count == 2  # No cached approval or automatic retry.
    call = transport.request.call_args
    assert call.args == ("POST", "/internal/v1/clinical-snapshots")
    assert call.kwargs["json"] == payload()
    assert "Authorization" not in call.kwargs["headers"]  # Reviewed transport owns credentials.


def test_pipeline_cannot_assert_a_user_or_grant_through_snapshot_body():
    transport = Mock()
    with pytest.raises(ValueError, match="contract validation"):
        Client(transport, str(uuid4())).create_snapshot({**payload(), "principal": "forged"})
    transport.request.assert_not_called()
