import argparse
import json
from pathlib import Path

from .files import EvidenceError, read_json
from .readiness import readiness_report
from .recovery import compare_recovery


def main():
    parser = argparse.ArgumentParser(
        description="Offline evidence only; never performs deployment, backup or restore"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    release = commands.add_parser("readiness")
    release.add_argument("--root", type=Path, required=True)
    recovery = commands.add_parser("compare-recovery")
    recovery.add_argument("--before", type=Path, required=True)
    recovery.add_argument("--after", type=Path, required=True)
    recovery.add_argument("--artifacts", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.command == "readiness":
            result = readiness_report(args.root)
        else:
            result = compare_recovery(read_json(args.before), read_json(args.after), args.artifacts)
    except EvidenceError, OSError, ValueError, KeyError, TypeError, AttributeError, IndexError:
        print(json.dumps({"schema_version": "1.0.0", "error_code": "evidence_check_failed"}))
        return 1
    print(json.dumps(result, sort_keys=True, indent=2))
    # Matching recovery inventories are a diagnostic pass only. Readiness never
    # returns a release pass: no identity, scan, crypto or human verifier exists.
    return 2 if args.command == "readiness" else 0


if __name__ == "__main__":
    raise SystemExit(main())
