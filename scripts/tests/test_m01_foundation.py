"""Dependency-free regressions for publication and destructive-test boundaries."""

from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(
        name.replace("-", "_"), ROOT / "scripts" / (name + ".py")
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


publication = load("validate-publication")
disposable = load("disposable-compose")
boundaries = load("check-open-source-boundaries")


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.payload = tomllib.loads((ROOT / "publication/components.toml").read_text())

    def test_complete_workspace_inventory(self):
        self.assertEqual(publication.validate(ROOT, self.payload), [])

    def test_publication_requires_separate_decision(self):
        self.payload["publication_enabled"] = True
        self.assertTrue(publication.validate(ROOT, self.payload))
        self.payload["publication_enabled"] = False
        self.payload["components"][0]["publish"] = True
        self.assertTrue(publication.validate(ROOT, self.payload))

    def test_unclassified_package_fails_closed(self):
        self.payload["components"] = [
            c for c in self.payload["components"] if c["path"] != "services/ehrfire"
        ]
        self.assertIn(
            "Unclassified package: services/ehrfire", publication.validate(ROOT, self.payload)
        )

    def test_public_dependency_on_private_core_is_rejected(self):
        for c in self.payload["components"]:
            if c["name"] == "ehrfire-core":
                c["visibility"] = "private"
        self.assertTrue(
            any(
                "Public dependency violation" in e for e in publication.validate(ROOT, self.payload)
            )
        )

    def test_paths_duplicates_and_unknown_fields_rejected(self):
        for key, value in [("path", "../outside"), ("visibility", "public"), ("kind", "magic")]:
            payload = copy.deepcopy(self.payload)
            payload["components"][0][key] = value
            self.assertTrue(publication.validate(ROOT, payload))
        self.payload["components"].append(self.payload["components"][0])
        self.assertTrue(publication.validate(ROOT, self.payload))

    def test_chart_orm_import_bypass_is_detected(self):
        with tempfile.TemporaryDirectory(dir=ROOT / ".cache") as name:
            folder = Path(name)
            (folder / "bypass.py").write_text(
                "from ehrfire_core.fhir_store.models import FhirResource\n"
            )
            self.assertTrue(boundaries.check_imports(folder, ("ehrfire_core.fhir_store.models",)))

    def test_workflows_cannot_publish(self):
        for path in (ROOT / ".github/workflows").glob("*.yml"):
            text = path.read_text()
            for forbidden in [
                "push: true",
                "packages: write",
                "contents: write",
                "git push --mirror",
            ]:
                self.assertNotIn(forbidden, text)


class DisposableTests(unittest.TestCase):
    def setUp(self):
        self.project = "hipercare-disposable-" + "a" * 24
        self.config = {
            "name": self.project,
            "volumes": {"db": {"name": self.project + "_db"}},
            "services": {},
        }

    def test_only_own_new_project_is_allowed(self):
        disposable.validate_config(self.config, self.project)
        for name in ["hipercare-development", "hipercare-test", "hipercare-production", ""]:
            with self.assertRaises(ValueError):
                disposable.validate_config(self.config, name)

    def test_external_or_retained_volumes_rejected(self):
        for volume in [
            {"name": "hipercare_production_db"},
            {"name": self.project + "_db", "external": True},
        ]:
            self.config["volumes"]["db"] = volume
            with self.assertRaises(ValueError):
                disposable.validate_config(self.config, self.project)

    def test_writable_host_bind_and_fixed_container_rejected(self):
        for service in [
            {"container_name": "operator-database"},
            {"build": {"context": "."}, "image": "operator-retained:test"},
            {"volumes": [{"type": "bind", "source": "/data"}]},
        ]:
            self.config["services"]["db"] = service
            with self.assertRaises(ValueError):
                disposable.validate_config(self.config, self.project)

    def test_shell_cleanup_is_no_longer_destructive(self):
        for name in ["test-integration.sh", "restore-smoke-test.sh"]:
            text = (ROOT / "scripts" / name).read_text()
            self.assertNotIn("down -v", text)
            self.assertIn("disposable-compose.py", text)


class NamespaceTests(unittest.TestCase):
    def test_backend_contains_no_ui_package(self):
        self.assertFalse(list((ROOT / "projects/ehrfire").rglob("package.json")))
        metadata = json.loads((ROOT / "apps/ehrfire-web/package.json").read_text())
        self.assertEqual(metadata["license"], "Apache-2.0")

    def test_legacy_migration_labels_are_not_renamed(self):
        base = ROOT / "projects/ehrfire/packages/ehrfire-core/src/ehrfire_core"
        for app, label in [("tenancy", "emrfire_tenancy"), ("fhir_store", "emrfire_fhir_store")]:
            self.assertIn(f'label = "{label}"', (base / app / "apps.py").read_text())
            self.assertTrue((base / app / "migrations/0001_initial.py").is_file())


if __name__ == "__main__":
    unittest.main()
