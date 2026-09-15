"""Dependency-free tests for honest milestone evidence/status reporting."""

from __future__ import annotations

import copy
import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "check-m00-readiness.py"
SPEC = importlib.util.spec_from_file_location("m00_readiness", SCRIPT)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("Cannot load readiness checker")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class ReadinessTests(unittest.TestCase):
    """Metadata validation cannot silently convert pending reviews into DONE."""

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "evidence.md").write_text("Synthetic test evidence only.\n")
        self.payload = {
            "schema_version": "1.0.0",
            "milestone": "M00",
            "tasks": [
                {"id": task, "status": "TODO", "evidence": ["evidence.md"]}
                for task in sorted(checker.TASK_IDS)
            ],
            "approvals": {
                gate: {"status": "PENDING", "reviewer": "", "evidence": ""}
                for gate in checker.APPROVAL_IDS
            },
        }

    def plan(self, payload=None) -> str:
        payload = payload if payload is not None else self.payload
        return "\n".join(
            f"- [{'x' if task['status'] == 'DONE' else ' '}] "
            f"`[{task['status']}]` **{task['id']}** Synthetic task"
            for task in payload["tasks"]
        )

    def validate(self, payload=None, plan=None):
        payload = payload if payload is not None else self.payload
        return checker.validate_register(
            payload, root=self.root, plan=plan if plan is not None else self.plan(payload)
        )

    def test_pending_is_valid_metadata_but_not_complete(self) -> None:
        errors, pending = self.validate()
        self.assertEqual(errors, [])
        self.assertEqual(len(pending), 16)

    def test_deferred_tasks_are_open_not_implicitly_approved(self) -> None:
        self.payload["tasks"][3]["status"] = "DEFERRED"
        errors, pending = self.validate()
        self.assertEqual(errors, [])
        self.assertIn("M00-T04", pending)
        self.assertIn("approval:workflow", pending)

    def test_done_requires_all_its_approvals(self) -> None:
        self.payload["tasks"][7]["status"] = "DONE"
        errors, _ = self.validate()
        self.assertTrue(any("approved publication" in error for error in errors))
        self.assertTrue(any("approved launch" in error for error in errors))

    def test_approval_needs_named_reviewer_and_local_evidence(self) -> None:
        approval = self.payload["approvals"]["workflow"]
        approval["status"] = "APPROVED"
        errors, _ = self.validate()
        self.assertTrue(any("named reviewer" in error for error in errors))
        approval["reviewer"] = "Synthetic reviewer"
        errors, _ = self.validate()
        self.assertTrue(any("sign-off evidence" in error for error in errors))

    def test_complete_fixture_has_no_pending_items(self) -> None:
        for task in self.payload["tasks"]:
            task["status"] = "DONE"
        for approval in self.payload["approvals"].values():
            approval.update(
                status="APPROVED", reviewer="Synthetic reviewer", evidence="evidence.md"
            )
        self.assertEqual(self.validate(), ([], []))

    def test_stale_plan_checkbox_or_status_is_rejected(self) -> None:
        for plan in [self.plan().replace("[ ]", "[x]", 1), self.plan().replace("TODO", "DONE", 1)]:
            with self.subTest(plan=plan):
                errors, _ = self.validate(plan=plan)
                self.assertTrue(any("checkbox/status" in error for error in errors))

    def test_duplicate_plan_entry_is_rejected(self) -> None:
        errors, _ = self.validate(plan=self.plan() + "\n" + self.plan().splitlines()[0])
        self.assertTrue(any("duplicated" in error for error in errors))

    def test_missing_duplicate_and_unknown_tasks_are_rejected(self) -> None:
        for change in ("missing", "duplicate", "unknown"):
            payload = copy.deepcopy(self.payload)
            if change == "missing":
                payload["tasks"].pop()
            elif change == "duplicate":
                payload["tasks"].append(payload["tasks"][0])
            else:
                payload["tasks"][0]["id"] = "M01-T01"
            with self.subTest(change=change):
                self.assertTrue(self.validate(payload)[0])

    def test_invalid_status_and_evidence_are_rejected(self) -> None:
        for key, value in (("status", "SUCCESS"), ("evidence", []), ("evidence", ["missing.md"])):
            payload = copy.deepcopy(self.payload)
            payload["tasks"][0][key] = value
            with self.subTest(key=key, value=value):
                self.assertTrue(self.validate(payload)[0])

    def test_external_absolute_and_parent_escape_evidence_is_rejected(self) -> None:
        paths = (
            "https://example.invalid/review",
            str(self.root / "evidence.md"),
            "../outside",
            "invalid\x00path",
        )
        for path in paths:
            with self.subTest(path=path):
                self.assertFalse(checker.evidence_exists(self.root, path))

    def test_symlink_escape_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as external:
            outside = Path(external) / "outside.md"
            outside.write_text("Synthetic external evidence")
            (self.root / "link.md").symlink_to(outside)
            self.assertFalse(checker.evidence_exists(self.root, "link.md"))

    def test_unknown_schema_milestone_or_approval_set_is_rejected(self) -> None:
        for key, value in (("schema_version", "2.0.0"), ("milestone", "M01"), ("approvals", {})):
            payload = copy.deepcopy(self.payload)
            payload[key] = value
            with self.subTest(key=key):
                self.assertTrue(self.validate(payload)[0])

    def test_invalid_record_shapes_fail_closed(self) -> None:
        for value in (None, [], "not a register", {"schema_version": "1.0.0"}):
            with self.subTest(value=value):
                errors, _ = checker.validate_register(value, root=self.root, plan="")
                self.assertTrue(errors)

    def test_invalid_approval_status_or_record_is_rejected(self) -> None:
        for value in ({"status": []}, {"status": "PERHAPS"}, []):
            payload = copy.deepcopy(self.payload)
            payload["approvals"]["workflow"] = value
            with self.subTest(value=value):
                self.assertTrue(self.validate(payload)[0])

    def test_missing_or_invalid_task_records_are_rejected(self) -> None:
        for value in (None, [None], []):
            payload = copy.deepcopy(self.payload)
            payload["tasks"] = value
            with self.subTest(value=value):
                errors, _ = checker.validate_register(payload, root=self.root, plan="")
                self.assertTrue(errors)

    def test_strict_cli_rejects_pending_and_normal_cli_reports_it(self) -> None:
        with patch.object(checker, "validate_register", return_value=([], ["M00-T04"])):
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(checker.main([]), 0)
                self.assertEqual(checker.main(["--require-complete"]), 2)
            self.assertIn("incomplete", output.getvalue())


if __name__ == "__main__":
    unittest.main()
