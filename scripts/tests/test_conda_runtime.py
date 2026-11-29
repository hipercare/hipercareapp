"""Conda target and no-sync guards, without installing or removing any packages."""

import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "conda_runtime_tests", ROOT / "scripts/conda_runtime.py"
)
runtime = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runtime)


class CondaTargetTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(dir=ROOT / ".cache")
        self.addCleanup(directory.cleanup)
        self.prefix = Path(directory.name) / "hipercare"
        (self.prefix / "conda-meta").mkdir(parents=True)
        (self.prefix / "conda-meta/history").write_text("synthetic environment marker")
        (self.prefix / "bin").mkdir()
        self.python = self.prefix / "bin/python"
        self.python.write_text("not an executable; only validation is tested")
        self.enterContext(patch.object(sys, "prefix", str(self.prefix)))
        self.enterContext(patch.object(sys, "base_prefix", str(self.prefix)))
        self.enterContext(patch.object(sys, "executable", str(self.python)))
        self.enterContext(
            patch.dict(
                os.environ,
                {
                    "CONDA_PREFIX": str(self.prefix),
                    "CONDA_DEFAULT_ENV": "hipercare",
                    "VIRTUAL_ENV": "",
                    "UV_PROJECT_ENVIRONMENT": "",
                    "UV_PYTHON": "",
                },
            )
        )

    def test_owned_matching_conda_is_accepted(self):
        self.assertEqual(runtime.require_conda(), self.prefix)

    def test_missing_base_wrong_prefix_and_nested_venv_are_rejected(self):
        for key, value in (
            ("CONDA_PREFIX", ""),
            ("CONDA_PREFIX", str(self.prefix.parent)),
            ("CONDA_DEFAULT_ENV", "base"),
            ("CONDA_DEFAULT_ENV", "other"),
            ("VIRTUAL_ENV", str(self.prefix / ".venv")),
            ("UV_PROJECT_ENVIRONMENT", str(self.prefix.parent)),
            ("UV_PYTHON", "3.14"),
        ):
            with self.subTest(key=key), patch.dict(os.environ, {key: value}):
                with self.assertRaises(runtime.CondaRuntimeError):
                    runtime.require_conda()
        with patch.object(sys, "base_prefix", str(self.prefix.parent)):
            with self.assertRaises(runtime.CondaRuntimeError):
                runtime.require_conda()

    def test_missing_linked_and_unowned_metadata_are_rejected(self):
        history = self.prefix / "conda-meta/history"
        history.unlink()
        with self.assertRaises(runtime.CondaRuntimeError):
            runtime.require_conda()
        history.symlink_to(self.python)
        with self.assertRaises(runtime.CondaRuntimeError):
            runtime.require_conda()
        history.unlink()
        history.write_text("synthetic")
        with patch.object(runtime.os, "getuid", return_value=os.getuid() + 1):
            with self.assertRaises(runtime.CondaRuntimeError):
                runtime.require_conda()

    def test_foreign_python_cannot_target_conda(self):
        with patch.object(sys, "executable", str(self.prefix / "conda-meta/../../outside")):
            with self.assertRaises(runtime.CondaRuntimeError):
                runtime.require_conda()

    def test_runner_pins_no_sync_and_preserves_application_configuration(self):
        with (
            patch.dict(
                os.environ,
                {
                    "PYTHONPATH": "/untrusted",
                    "UV_NO_SYNC": "0",
                    "UV_LOCKED": "0",
                    "HIPERCARE_ENV": "development",
                },
            ),
            patch.object(runtime.os, "execvpe") as execute,
        ):
            self.assertEqual(runtime.main(["--", "python", "-c", "pass"]), 0)
        command, argv, env = execute.call_args.args
        self.assertEqual(command, str(self.python))
        self.assertEqual(argv, [str(self.python), "-E", "-s", "-c", "pass"])
        self.assertEqual(env["UV_PROJECT_ENVIRONMENT"], str(self.prefix))
        self.assertEqual(env["UV_NO_SYNC"], "1")
        self.assertEqual(env["UV_LOCKED"], "1")
        self.assertEqual(env["UV_PYTHON_DOWNLOADS"], "never")
        self.assertEqual(env["HIPERCARE_ENV"], "development")
        self.assertNotIn("PYTHONPATH", env)

    def test_guard_fails_before_command_and_does_not_echo_secrets(self):
        output = io.StringIO()
        with (
            patch.dict(os.environ, {"VIRTUAL_ENV": "synthetic-secret-marker"}),
            patch.object(runtime.os, "execvpe") as execute,
            redirect_stderr(output),
        ):
            self.assertEqual(runtime.main(["--", "unavailable"]), 2)
        execute.assert_not_called()
        self.assertNotIn("synthetic-secret-marker", output.getvalue())

    def test_direct_check_body_requires_no_sync_environment(self):
        with redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()):
            self.assertEqual(runtime.main(["--check-runtime"]), 2)
            with patch.dict(os.environ, runtime.runtime_environment(self.prefix)):
                self.assertEqual(runtime.main(["--check-runtime"]), 0)


class CondaWrapperTests(unittest.TestCase):
    def test_check_entry_rejects_missing_conda_without_running_suite(self):
        env = {**os.environ, "CONDA_PREFIX": "", "CONDA_DEFAULT_ENV": ""}
        result = subprocess.run(  # noqa: S603 - fixed local guard, no install
            ["/bin/sh", str(ROOT / "scripts/check.sh")],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Activate Conda hipercare", result.stderr)

    def test_real_runner_uses_current_conda_without_pythonpath_injection(self):
        try:
            runtime.require_conda()
        except runtime.CondaRuntimeError:
            self.skipTest("Actual runner integration requires activated Conda hipercare")
        with tempfile.TemporaryDirectory(dir=ROOT / ".cache") as directory:
            (Path(directory) / "sitecustomize.py").write_text("raise RuntimeError('injection')")
            result = subprocess.run(  # noqa: S603 - trusted interpreter, synthetic checks
                [
                    "/bin/sh",
                    str(ROOT / "scripts/conda-run.sh"),
                    "python",
                    "-c",
                    "import os,sys; assert sys.prefix == os.environ['CONDA_PREFIX']; "
                    "assert sys.prefix == sys.base_prefix; assert os.environ['UV_NO_SYNC'] == '1'; "
                    "assert 'PYTHONPATH' not in os.environ; print('conda-ok')",
                ],
                env={**os.environ, "PYTHONPATH": directory},
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "conda-ok\n")


if __name__ == "__main__":
    unittest.main()
