import importlib.util
import os
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "measure-synthetic-capacity.py"


class CapacitySafetyTests(unittest.TestCase):
    def test_invalid_sample_bounds_deny_before_django_import(self):
        for samples in ("0", "101"):
            result = subprocess.run(  # noqa: S603 - fixed local diagnostic script and argv
                [sys.executable, str(SCRIPT), "--samples", samples],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("samples must be between", result.stderr)

    def test_inherited_database_broker_or_secret_denied_without_echo(self):
        for key in ("HIPERCARE_DATABASE_URL", "CELERY_BROKER_URL", "DJANGO_SECRET_KEY"):
            result = subprocess.run(  # noqa: S603 - fixed local script, synthetic environment sentinel
                [sys.executable, str(SCRIPT), "--samples", "1"],
                env={**os.environ, key: "synthetic-secret-sentinel"},
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Refusing inherited", result.stderr)
            self.assertNotIn("synthetic-secret-sentinel", result.stderr + result.stdout)

    def test_measurement_summary_has_no_invented_slo(self):
        spec = importlib.util.spec_from_file_location("capacity_diagnostic", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertEqual(
            module.summary([3.0, 1.0, 2.0]),
            {
                "samples": 3,
                "median_ms": 2.0,
                "p95_ms": 3.0,
                "max_ms": 3.0,
            },
        )
