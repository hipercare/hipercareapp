import importlib.util
import json
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "candidate_checks", ROOT / "scripts/check-publication-candidates.py"
)
CANDIDATES = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CANDIDATES)


class CandidateChecks(unittest.TestCase):
    def test_all_local_profiles_validate_without_approving_release(self):
        reports = CANDIDATES.check(ROOT)
        self.assertEqual(
            set(reports),
            {"ehrfire-backend", "access-evaluation", "generic-converter", "browser-client"},
        )
        self.assertTrue(all(not item["publication_authorized"] for item in reports.values()))

    def test_standalone_browser_config_has_no_private_parent(self):
        config = json.loads((ROOT / "packages/ehrfire-client/tsconfig.json").read_text())
        metadata = json.loads((ROOT / "packages/ehrfire-client/package.json").read_text())
        self.assertNotIn("extends", config)
        self.assertTrue(metadata["private"])
        self.assertIn("typescript", metadata["devDependencies"])

    def test_standalone_scripts_refuse_inherited_operator_coordinates_before_build(self):
        for script in (
            "scripts/test-standalone.sh",
            "packages/pydantic-djmodel/scripts/check-standalone.sh",
        ):
            for key in ("UV_INDEX_URL", "EHRFIRE_DATABASE_URL"):
                result = subprocess.run(  # noqa: S603 - fixed local scripts, synthetic sentinel
                    ["/bin/sh", str(ROOT / script)],
                    cwd=ROOT,
                    env={**os.environ, key: "synthetic-private-sentinel"},
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Refusing inherited", result.stderr)
                self.assertNotIn("synthetic-private-sentinel", result.stdout + result.stderr)

    def test_browser_runner_refuses_private_registry_before_copy_or_execution(self):
        result = subprocess.run(  # noqa: S603 - fixed local script and synthetic sentinel
            ["/bin/sh", str(ROOT / "scripts/test-standalone-browser.sh")],
            cwd=ROOT,
            env={**os.environ, "NPM_CONFIG_REGISTRY": "synthetic-private-sentinel"},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Refusing inherited", result.stderr)
        self.assertNotIn("synthetic-private-sentinel", result.stderr + result.stdout)
