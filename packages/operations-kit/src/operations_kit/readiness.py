"""Offline source inventory and an intentionally non-authorizing release gate."""

import re
import tomllib
from pathlib import Path

from .files import EvidenceError, file_hash, safe_file

CONTROL_IDS = (
    "clinical-scope-and-jurisdiction",
    "identity-and-session-policy",
    "network-tls-and-roles",
    "key-management-and-rotation",
    "rabbitmq-failure-and-delivery",
    "measured-capacity-and-slos",
    "encrypted-restore-and-rpo-rto",
    "locked-builds-sboms-and-scans",
    "independent-security-review",
    "accessibility-and-incident-operations",
    "official-fhir-and-runtime-matrix",
    "accountable-release-review",
)
DOCKERFILES = ("ehrfire-api", "pipeline-api", "pipeline-worker", "web")


def readiness_report(root):
    root = Path(root)
    lock_status = {
        name: ("present-unverified" if (root / name).is_file() else "missing")
        for name in ("uv.lock", "pnpm-lock.yaml")
    }
    images = []
    source_evidence = {}
    for service in DOCKERFILES:
        relative = f"infra/docker/{service}.Dockerfile"
        path = safe_file(root, relative)
        source_evidence[relative] = file_hash(path)
        aliases = set()
        for line in path.read_text().splitlines():
            parts = line.split()
            if not parts or parts[0].upper() != "FROM":
                continue
            ref = parts[1]
            if not re.fullmatch(r"[A-Za-z0-9./:_-]+(?:@sha256:[0-9a-f]{64})?", ref):
                raise EvidenceError("invalid_image_reference")
            if ref not in aliases:
                images.append(
                    {
                        "service": service,
                        "reference": ref,
                        "digest_pinned": bool(re.fullmatch(r"[^\s@]+@sha256:[0-9a-f]{64}", ref)),
                    }
                )
            if len(parts) == 4 and parts[2].upper() == "AS":
                aliases.add(parts[3])
    distributions = []
    metadata = tomllib.loads(safe_file(root, "pyproject.toml").read_text())
    for member in metadata["tool"]["uv"]["workspace"]["members"]:
        path = safe_file(root, f"{member}/pyproject.toml")
        project = tomllib.loads(path.read_text())["project"]
        distributions.append(
            {
                "name": project["name"],
                "version": project["version"],
                "metadata_sha256": file_hash(path),
                "dependencies_resolved": False,
            }
        )
    return {
        "schema_version": "1.0.0",
        "classification": "source-only",
        "locks": lock_status,
        "base_images": images,
        "distributions": distributions,
        "source_evidence": source_evidence,
        "controls": {name: "not-verified" for name in CONTROL_IDS},
        "sbom_generated": False,
        "vulnerability_scan_executed": False,
        "signature_verified": False,
        "release_authorized": False,
    }
