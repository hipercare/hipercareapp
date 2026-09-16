#!/usr/bin/env python3
"""Check explicit local rehearsal coverage; never copy history or approve publication."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages/operations-kit/src"))

from operations_kit.extraction import configuration, digest, encoded, prepare  # noqa: E402


def check(root):
    spec, components, _ = configuration(root)
    tracked = (
        subprocess.run(
            ["git", "ls-files", "-z"],  # noqa: S607 - fixed read-only local Git command
            cwd=root,
            capture_output=True,
            check=True,
        )
        .stdout.decode()
        .split("\0")
    )
    covered = {entry["path"] for entry in spec["files"]}
    intended = [
        component
        for component in components.values()
        if component["visibility"] == "intended-public"
    ]
    for path in tracked:
        owners = [item for item in components.values() if path.startswith(item["path"] + "/")]
        owner = max(owners, key=lambda item: len(item["path"]), default=None)
        if owner in intended and path not in covered:
            raise ValueError("Tracked intended-public file missing from explicit allowlist")
    reports = {}
    for profile in spec["profiles"]:
        report, _ = prepare(root, profile)
        reports[profile] = {
            "files": len(report["files"]),
            "manifest_sha256": digest(encoded(report)),
            "publication_authorized": False,
        }
    return reports


def main():
    try:
        reports = check(ROOT)
    except OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError:
        print("Local candidate validation failed; no publication authorized", file=sys.stderr)
        return 1
    print(
        json.dumps({"schema_version": "1.0.0", "local_profiles": reports}, sort_keys=True, indent=2)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
