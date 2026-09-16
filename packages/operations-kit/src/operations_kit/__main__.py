import argparse
import json
from pathlib import Path

from .distributions import inspect_wheel
from .extraction import materialize, prepare, verify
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
    wheel = commands.add_parser("inspect-wheel")
    wheel.add_argument("--root", type=Path, required=True)
    wheel.add_argument("--profile", required=True)
    wheel.add_argument("--artifact", type=Path, required=True)
    for name in ("extraction-plan", "extraction-rehearse", "extraction-verify"):
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, required=True)
        if name == "extraction-verify":
            command.add_argument("--candidate", type=Path, required=True)
        else:
            command.add_argument("--profile", required=True)
    args = parser.parse_args()
    try:
        if args.command == "readiness":
            result = readiness_report(args.root)
        elif args.command == "inspect-wheel":
            result = inspect_wheel(args.root, args.profile, args.artifact)
        elif args.command == "extraction-plan":
            result, _ = prepare(args.root, args.profile)
        elif args.command == "extraction-rehearse":
            destination, report = materialize(args.root, args.profile)
            result = {
                "schema_version": "1.0.0",
                "publication_authorized": False,
                "candidate": destination.relative_to(args.root.resolve()).as_posix(),
                "profile": report["profile"],
                "files": len(report["files"]),
            }
        elif args.command == "extraction-verify":
            result = verify(args.root, args.candidate)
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
