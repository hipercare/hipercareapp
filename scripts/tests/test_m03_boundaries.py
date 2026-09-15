from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "m03_boundary_checker", ROOT / "scripts/check-open-source-boundaries.py"
)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class M03Boundaries(unittest.TestCase):
    def test_m04_storage_and_scope_imports_are_internal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "consumer.py"
            for module in checker.KERNEL_INTERNALS:
                for source in (
                    f"from {module} import internal",
                    f'importlib.import_module("{module}")',
                ):
                    path.write_text(source)
                    self.assertIn(module, checker.imported_modules(path))

    def test_legacy_import_forms_are_detected(self):
        examples = [
            "from fhir.resources import R4B",
            "import fhir.resources.R4.patient",
            "from fhir.resources.STU3.patient import Patient",
            'importlib.import_module("fhir.resources.R4B.patient")',
            '__import__("fhir.resources.STU3")',
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "example.py"
            for source in examples:
                path.write_text(source)
                self.assertTrue(
                    any(
                        name.startswith(("fhir.resources.R4", "fhir.resources.STU3"))
                        for name in checker.imported_modules(path)
                    ),
                    source,
                )

    def test_generated_projection_app_is_not_installed_in_backends(self):
        for directory in (
            ROOT / "services/ehrfire",
            ROOT / "services/pipeline",
            ROOT / "projects/ehrfire/apps/api",
        ):
            for path in directory.rglob("*settings*.py"):
                self.assertNotIn("ehrfire_fhir_r5.generated", path.read_text())
