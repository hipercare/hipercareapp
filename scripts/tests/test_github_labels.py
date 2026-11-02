"""Offline label catalog and CLI safety tests; never call GitHub."""

import contextlib
import copy
import importlib.util
import io
import json
import os
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "github_labels", ROOT / "scripts/create-github-labels.py"
)
LABELS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LABELS)


class LabelTests(unittest.TestCase):
    def setUp(self):
        self.catalog = json.loads(LABELS.MANIFEST.read_text())
        self.labels = LABELS.load_labels(LABELS.MANIFEST)

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = LABELS.main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def test_catalog_validates_all_namespaces(self):
        self.assertEqual({item["name"].split(":")[0] for item in self.labels}, LABELS.NAMESPACES)
        self.assertEqual(len({item["name"] for item in self.labels}), len(self.labels))

    def test_default_and_explicit_dry_run_need_no_cli_or_network(self):
        for flags in ([], ["--dry-run"]):
            with (
                patch.object(LABELS.subprocess, "run") as run,
                patch.object(LABELS.shutil, "which") as which,
            ):
                code, out, err = self.run_cli("--repo", "example/synthetic", *flags)
            self.assertEqual(code, 0)
            self.assertEqual(err, "")
            self.assertIn("no GitHub calls", out)
            self.assertIn("github.com/example/synthetic", out)
            self.assertEqual(out.count("gh label create "), len(self.labels))
            run.assert_not_called()
            which.assert_not_called()

    def test_repository_is_required_and_cannot_be_inferred(self):
        with (
            patch.dict(os.environ, {"GH_REPO": "wrong/target"}),
            patch.object(LABELS.subprocess, "run") as run,
        ):
            with self.assertRaises(SystemExit) as error:
                self.run_cli("--apply")
        self.assertEqual(error.exception.code, 2)
        run.assert_not_called()

    def test_invalid_repository_or_conflicting_modes_fail_before_calls(self):
        for repo in (
            "https://github.com/owner/repo",
            "other.host/owner/repo",
            "owner/repo/extra",
            "owner/repo;echo",
            "owner/..",
            "owner/.",
            "-owner/repo",
            "owner/with space",
            "owner/",
        ):
            with self.subTest(repo=repo), patch.object(LABELS.subprocess, "run") as run:
                with self.assertRaises(SystemExit):
                    self.run_cli("--repo", repo, "--apply")
                run.assert_not_called()
        with self.assertRaises(SystemExit):
            self.run_cli("--repo", "example/synthetic", "--apply", "--dry-run")

    def test_invalid_catalogs_fail_completely_before_apply(self):
        invalid = [[], {}, {**self.catalog, "schema_version": True}]
        invalid.append({**self.catalog, "schema_version": 2})
        invalid.append({**self.catalog, "labels": []})
        invalid.append({**self.catalog, "extra": "not allowed"})
        invalid.append({**self.catalog, "labels": [self.labels[0], self.labels[0]]})
        invalid.append({**self.catalog, "labels": [None]})
        for field, value in (
            ("name", "area:Backend"),
            ("name", "unknown:backend"),
            ("name", "area:" + "a" * 50),
            ("color", "#ffffff"),
            ("color", "gggggg"),
            ("description", ""),
            ("description", "x" * 101),
            ("description", "new\nline"),
            ("description", 7),
        ):
            changed = copy.deepcopy(self.catalog)
            # A late bad entry must prevent even the first mutation.
            changed["labels"][-1][field] = value
            invalid.append(changed)
        for payload in invalid:
            with self.subTest(payload_type=type(payload).__name__):
                with (
                    patch.object(Path, "read_text", return_value=json.dumps(payload)),
                    patch.object(LABELS.subprocess, "run") as run,
                ):
                    code, _, _ = self.run_cli("--repo", "example/synthetic", "--apply")
                self.assertEqual(code, 2)
                run.assert_not_called()

    def test_missing_or_malformed_manifest_does_not_echo_contents(self):
        for error in (
            OSError("synthetic-sensitive-value"),
            ValueError("synthetic-sensitive-value"),
        ):
            with (
                patch.object(Path, "read_text", side_effect=error),
                patch.object(LABELS.subprocess, "run") as run,
            ):
                code, out, err = self.run_cli("--repo", "example/synthetic", "--apply")
            self.assertEqual(code, 2)
            self.assertNotIn("synthetic-sensitive-value", out + err)
            run.assert_not_called()
        with (
            patch.object(Path, "read_text", return_value="invalid JSON"),
            patch.object(LABELS.subprocess, "run") as run,
        ):
            code, _, _ = self.run_cli("--repo", "example/synthetic", "--apply")
        self.assertEqual(code, 2)
        run.assert_not_called()

    def test_missing_cli_fails_without_mutation(self):
        with (
            patch.object(LABELS.shutil, "which", return_value=None),
            patch.object(LABELS.subprocess, "run") as run,
        ):
            code, _, err = self.run_cli("--repo", "example/synthetic", "--apply")
        self.assertEqual(code, 2)
        self.assertIn("required only for --apply", err)
        run.assert_not_called()

    def test_apply_uses_explicit_host_repo_and_exact_name_upserts(self):
        with (
            patch.object(LABELS.shutil, "which", return_value="/synthetic/gh"),
            patch.dict(
                os.environ,
                {"GH_REPO": "wrong/target", "GH_HOST": "wrong.invalid", "GH_DEBUG": "api"},
            ),
            patch.object(
                LABELS.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)
            ) as run,
        ):
            code, _, err = self.run_cli("--repo", "example/synthetic", "--apply")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(run.call_count, len(self.labels))
        for call, label in zip(run.call_args_list, self.labels, strict=True):
            self.assertEqual(
                call.args[0], LABELS.label_command("/synthetic/gh", "example/synthetic", label)
            )
            self.assertEqual(call.kwargs["env"]["GH_HOST"], "github.com")
            self.assertEqual(call.kwargs["env"]["GH_PROMPT_DISABLED"], "1")
            self.assertNotIn("GH_DEBUG", call.kwargs["env"])
            self.assertNotIn("shell", call.kwargs)
            self.assertEqual(call.kwargs["stdin"], subprocess.DEVNULL)
            self.assertEqual(call.kwargs["timeout"], 60)

    def test_remote_failure_stops_without_raw_output_or_rollback(self):
        for failure in (
            subprocess.CompletedProcess([], 1, b"synthetic-sensitive", b"synthetic-sensitive"),
            subprocess.TimeoutExpired("synthetic-sensitive", 60),
            OSError("synthetic-sensitive"),
        ):
            with (
                patch.object(LABELS.shutil, "which", return_value="/synthetic/gh"),
                patch.object(
                    LABELS.subprocess,
                    "run",
                    side_effect=[subprocess.CompletedProcess([], 0), failure],
                ) as run,
            ):
                code, out, err = self.run_cli("--repo", "example/synthetic", "--apply")
            self.assertEqual(code, 1)
            self.assertEqual(run.call_count, 2)
            self.assertIn("1 labels confirmed", err)
            self.assertIn("may have applied", err)
            self.assertIn("reruns are safe", err)
            self.assertNotIn("synthetic-sensitive", out + err)

    def test_rerun_converges_and_preserves_unmanaged_labels(self):
        remote = {"unrelated": ("ffffff", "Preserve me")}
        first = self.labels[0]["name"]
        remote[first] = ("000000", "Old managed metadata")

        def fake_gh(command, **_kwargs):
            self.assertEqual(command[1:3], ["label", "create"])
            self.assertIn("--force", command)
            remote[command[3]] = (
                command[command.index("--color") + 1],
                command[command.index("--description") + 1],
            )
            return subprocess.CompletedProcess(command, 0)

        with (
            patch.object(LABELS.shutil, "which", return_value="/synthetic/gh"),
            patch.object(LABELS.subprocess, "run", side_effect=fake_gh),
        ):
            self.assertEqual(self.run_cli("--repo", "example/synthetic", "--apply")[0], 0)
            once = remote.copy()
            self.assertEqual(self.run_cli("--repo", "example/synthetic", "--apply")[0], 0)
        self.assertEqual(remote, once)
        self.assertEqual(remote["unrelated"], ("ffffff", "Preserve me"))
        self.assertEqual(len(remote), len(self.labels) + 1)


if __name__ == "__main__":
    unittest.main()
