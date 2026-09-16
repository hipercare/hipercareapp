"""Compare complete synthetic inventories. Never execute restore or assert encryption."""

import re
from uuid import UUID

from .files import EvidenceError, file_hash, safe_file

COMPONENTS = frozenset(
    {
        "ehrfire-versions",
        "ehrfire-authority-audit-outbox",
        "pipeline-jobs-reviews-outbox",
        "object-inventory",
        "configuration",
    }
)
DIGEST = re.compile(r"[0-9a-f]{64}\Z")


def validate_inventory(value, artifact_root):
    try:
        if (
            type(value) is not dict
            or set(value) != {"schema_version", "classification", "barrier_id", "components"}
            or value["schema_version"] != "1.0.0"
            or value["classification"] != "synthetic-only"
            or type(value["barrier_id"]) is not str
            or str(UUID(value["barrier_id"])) != value["barrier_id"]
            or type(value["components"]) is not dict
            or set(value["components"]) != COMPONENTS
        ):
            raise ValueError
        for item in value["components"].values():
            if type(item) is not dict or set(item) != {
                "records",
                "logical_sha256",
                "artifact",
                "artifact_sha256",
            }:
                raise ValueError
            if type(item["records"]) is not int or not 0 <= item["records"] <= 10_000_000:
                raise ValueError
            if not DIGEST.fullmatch(item["logical_sha256"]) or not DIGEST.fullmatch(
                item["artifact_sha256"]
            ):
                raise ValueError
            if not re.fullmatch(r"[0-9a-f-]{36}\.artifact", item["artifact"]):
                raise ValueError
            UUID(item["artifact"][:-9])
            if file_hash(safe_file(artifact_root, item["artifact"])) != item["artifact_sha256"]:
                raise ValueError
    except ValueError, TypeError, KeyError, OSError:
        raise EvidenceError("invalid_recovery_inventory_or_artifact") from None
    return value


def compare_recovery(before, after, artifact_root):
    before = validate_inventory(before, artifact_root)
    after = validate_inventory(after, artifact_root)
    if before["barrier_id"] != after["barrier_id"]:
        raise EvidenceError("recovery_barrier_mismatch")
    for component in COMPONENTS:
        old, new = before["components"][component], after["components"][component]
        if (old["records"], old["logical_sha256"]) != (new["records"], new["logical_sha256"]):
            raise EvidenceError("recovery_inventory_mismatch")
    return {
        "schema_version": "1.0.0",
        "classification": "synthetic-only",
        "inventory_match": True,
        "artifact_integrity_verified": True,
        "database_restore_verified": False,
        "encryption_verified": False,
        "quiescence_verified": False,
        "rpo_rto_approved": False,
        "release_authorized": False,
    }
