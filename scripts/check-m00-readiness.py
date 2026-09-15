#!/usr/bin/env python3
"""Check M00 engineering evidence; never substitute metadata for reviewer approval."""

from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "docs/architecture/m00-readiness.toml"
TASK_IDS = frozenset(f"M00-T{number:02}" for number in range(1, 11))
GATES = {
    "M00-T04": ("workflow",),
    "M00-T05": ("patient_policy",),
    "M00-T06": ("conformance",),
    "M00-T07": ("authorization",),
    "M00-T08": ("publication", "launch"),
}
APPROVAL_IDS = frozenset(gate for gates in GATES.values() for gate in gates)
STATUSES = frozenset({"DONE", "IN_PROGRESS", "DECISION", "BLOCKED", "TODO", "VERIFY", "DEFERRED"})


def evidence_exists(root: Path, value: object) -> bool:
    """Evidence must be a local file inside this checkout, not an external claim."""
    if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
        return False
    try:
        path = (root / value).resolve()
        return path.is_relative_to(root.resolve()) and path.is_file()
    except OSError, RuntimeError, ValueError:
        return False


def validate_register(payload: object, *, root: Path, plan: str) -> tuple[list[str], list[str]]:
    """Return structural errors and outstanding tasks/approvals independently."""
    errors: list[str] = []
    pending: list[str] = []
    if not isinstance(payload, dict) or payload.get("schema_version") != "1.0.0":
        return ["Unsupported or missing readiness schema_version"], []
    if payload.get("milestone") != "M00":
        errors.append("The register must describe milestone M00")
    approvals = payload.get("approvals")
    if not isinstance(approvals, dict) or set(approvals) != APPROVAL_IDS:
        return [*errors, "The required approval set is missing or unknown"], []
    approved: set[str] = set()
    for name, approval in sorted(approvals.items()):
        if not isinstance(approval, dict):
            errors.append(f"Invalid approval record: {name}")
            continue
        state = approval.get("status")
        if not isinstance(state, str) or state not in {"PENDING", "APPROVED"}:
            errors.append(f"Invalid approval status: {name}")
        elif state == "PENDING":
            pending.append(f"approval:{name}")
        else:
            reviewer = approval.get("reviewer")
            if not isinstance(reviewer, str) or not reviewer.strip():
                errors.append(f"Approved gate lacks a named reviewer: {name}")
            elif not evidence_exists(root, approval.get("evidence")):
                errors.append(f"Approved gate lacks local sign-off evidence: {name}")
            else:
                approved.add(name)

    tasks = payload.get("tasks")
    if not isinstance(tasks, list):
        return [*errors, "The task list is missing"], pending
    seen: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict):
            errors.append("Invalid task record")
            continue
        task_id = task.get("id")
        if not isinstance(task_id, str) or task_id not in TASK_IDS or task_id in seen:
            errors.append("Unknown or duplicate M00 task")
            continue
        seen.add(task_id)
        status = task.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"Invalid task status: {task_id}")
            continue
        evidence = task.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"Task lacks engineering evidence: {task_id}")
        elif any(not evidence_exists(root, path) for path in evidence):
            errors.append(f"Task references absent or external evidence: {task_id}")
        entries = re.findall(
            rf"^- \[([ x])\] `\[([A-Z_]+)\]` \*\*{re.escape(task_id)}\*\* .*?$",
            plan,
            flags=re.MULTILINE,
        )
        expected = ("x" if status == "DONE" else " ", status)
        if entries != [expected]:
            errors.append(f"PLAN.md checkbox/status is missing, duplicated or stale: {task_id}")
        if status == "DONE":
            for gate in GATES.get(task_id, ()):
                if gate not in approved:
                    errors.append(f"Task cannot be DONE without approved {gate}: {task_id}")
        else:
            pending.append(task_id)
    if seen != TASK_IDS:
        errors.append("The register must contain exactly M00-T01 through M00-T10")
    return errors, sorted(pending)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--require-complete",
        action="store_true",
        help="Check the original full scope, including deferred clinical/release approvals",
    )
    args = parser.parse_args(argv)
    try:
        payload = tomllib.loads(REGISTER.read_text(encoding="utf-8"))
        plan = (ROOT / "PLAN.md").read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:
        print(f"Cannot read M00 evidence: {type(exc).__name__}", file=sys.stderr)
        return 1
    errors, pending = validate_register(payload, root=ROOT, plan=plan)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("M00 evidence/status metadata is consistent; this is not clinical or release approval.")
    if pending:
        print("M00 remains incomplete: " + ", ".join(pending))
        return 2 if args.require_complete else 0
    print("M00 records are complete; sign-off authenticity still requires human review.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
