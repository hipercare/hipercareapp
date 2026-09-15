#!/usr/bin/env python3
"""Metadata-only smoke check by default; strict mode requires actual locked bytes."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "projects" / "ehrfire" / "packages" / "fhir-r5"
sys.path.insert(0, str(PACKAGE / "src"))
from ehrfire_fhir_r5.artifacts import read_json, validate_lock, verify_archive  # noqa: E402

LOCK_PATH = PACKAGE / "fhir-package-lock.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    try:
        lock = read_json(LOCK_PATH.read_text())
        core = validate_lock(lock, strict=args.strict)
        if args.archive:
            verify_archive(args.archive, lock, definitions=("Patient", "Observation"))
        elif args.strict:
            raise ValueError("Strict acceptance requires --archive, not just an integrity string")
        if args.archive:
            print(
                "Locked R5 archive bytes and bounded definition identities verified; "
                "conformance not established."
            )
        elif core["integrity"] is None:
            print("FHIR core metadata is valid; artifact integrity remains unresolved.")
        else:
            print("FHIR lock metadata is valid; archive bytes have not been checked in this run.")
        return 0
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
