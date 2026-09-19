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


class PoetryWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.metadata = tomllib.loads((ROOT / "pyproject.toml").read_text())
        self.components = tomllib.loads((ROOT / "publication/components.toml").read_text())[
            "components"
        ]
        self.workspace = self.metadata["tool"]["poetry"]["group"]["workspace"]

    def test_non_package_root_keeps_dev_tools_and_component_tests(self):
        self.assertIs(self.metadata["tool"]["poetry"]["package-mode"], False)
        self.assertEqual(self.metadata["tool"]["poetry"]["requires-poetry"], "==2.4.1")
        self.assertNotIn("uv", self.metadata["tool"])
        self.assertIn("click", self.metadata["dependency-groups"]["dev"])
        converter = tomllib.loads((ROOT / "packages/pydantic-djmodel/pyproject.toml").read_text())
        hypothesis = next(
            item for item in converter["dependency-groups"]["test"] if item.startswith("hypothesis")
        )
        self.assertIn(hypothesis, self.metadata["dependency-groups"]["test"])

    def test_poetry_must_not_create_or_reuse_project_venv(self):
        config = tomllib.loads((ROOT / "poetry.toml").read_text())
        self.assertIs(config["virtualenvs"]["create"], False)
        self.assertIs(config["virtualenvs"]["in-project"], False)

    def test_inventory_matches_editable_local_dependencies(self):
        self.assertEqual(publication.validate_python_workspace(self.metadata, self.components), [])

    def test_missing_extra_or_renamed_package_fails_closed(self):
        for change in ("missing", "extra", "renamed"):
            with self.subTest(change=change):
                metadata = copy.deepcopy(self.metadata)
                entries = metadata["tool"]["poetry"]["group"]["workspace"]["dependencies"]
                if change == "missing":
                    del entries["ehrfire-core"]
                elif change == "extra":
                    entries["unknown"] = {"path": "packages/unknown", "develop": True}
                else:
                    entries["different-name"] = entries.pop("ehrfire-core")
                self.assertTrue(publication.validate_python_workspace(metadata, self.components))

    def test_registry_noneditable_unsafe_or_malformed_entry_fails_closed(self):
        for value in (
            "*",
            {"version": "*"},
            {"path": "../outside", "develop": True},
            {"path": "/outside", "develop": True},
            {"path": "projects/ehrfire/packages/ehrfire-core", "develop": False},
            {"path": "projects/ehrfire/packages/ehrfire-core"},
            {"path": "projects/ehrfire/packages/ehrfire-core", "develop": True, "optional": True},
            {"path": [], "develop": True},
        ):
            with self.subTest(value=value):
                self.workspace["dependencies"]["ehrfire-core"] = value
                self.assertTrue(
                    publication.validate_python_workspace(self.metadata, self.components)
                )

    def test_duplicate_normalized_name_fails_closed(self):
        entries = self.workspace["dependencies"]
        entries["EHRFire_Core"] = entries["ehrfire-core"]
        self.assertTrue(publication.validate_python_workspace(self.metadata, self.components))

    def test_optional_workspace_fails_closed(self):
        self.workspace["optional"] = True
        self.assertTrue(publication.validate_python_workspace(self.metadata, self.components))

    def test_missing_or_malformed_poetry_workspace_fails_closed(self):
        for metadata in ({}, {"tool": {"uv": {"workspace": {"members": []}}}}, {"tool": []}):
            with self.subTest(metadata=metadata):
                self.assertTrue(publication.validate_python_workspace(metadata, self.components))
        self.workspace["dependencies"] = []
        self.assertTrue(publication.validate_python_workspace(self.metadata, self.components))


class PublicationInstalledDependenciesTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=ROOT / ".cache")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.package = self.root / "packages/browser-client"
        self.package.mkdir(parents=True)
        (self.package / "package.json").write_text(
            json.dumps({"name": "@example/client", "private": True})
        )
        self.payload = {
            "schema_version": "1.0.0",
            "publication_enabled": False,
            "components": [
                {
                    "name": "@example/client",
                    "path": "packages/browser-client",
                    "visibility": "intended-public",
                    "kind": "javascript",
                    "publish": False,
                }
            ],
        }

    def test_installed_dependency_links_and_metadata_are_not_source(self):
        installed = self.package / "node_modules"
        installed.mkdir()
        dependency = self.root / "node_modules/.pnpm/example/node_modules/example"
        dependency.mkdir(parents=True)
        (installed / "example").symlink_to(dependency, target_is_directory=True)
        # Even non-linked dependency metadata must not enter the source inventory.
        nested = installed / ".pnpm/nested/node_modules/nested"
        nested.mkdir(parents=True)
        (nested / "package.json").write_text("not maintained package metadata")
        (nested / "dependency").symlink_to(dependency, target_is_directory=True)
        self.assertEqual(publication.validate(self.root, self.payload), [])

    def test_source_file_directory_and_broken_links_remain_rejected(self):
        source = self.package / "src"
        source.mkdir()
        (source / "index.ts").write_text("export {};\n")
        for name, target in (
            ("linked.ts", source / "index.ts"),
            ("linked-directory", source),
            ("broken.ts", source / "absent.ts"),
        ):
            with self.subTest(name=name):
                link = self.package / name
                link.symlink_to(target, target_is_directory=target.is_dir())
                self.assertIn(
                    "Package contains a symlink: packages/browser-client",
                    publication.validate(self.root, self.payload),
                )
                link.unlink()

    def test_linked_dependency_root_remains_rejected(self):
        target = self.root / "installed"
        target.mkdir()
        (self.package / "node_modules").symlink_to(target, target_is_directory=True)
        self.assertIn(
            "Package contains a symlink: packages/browser-client",
            publication.validate(self.root, self.payload),
        )

    def test_linked_component_root_remains_rejected(self):
        target = self.root / "component-source"
        self.package.rename(target)
        self.package.symlink_to(target, target_is_directory=True)
        self.assertIn(
            "Invalid component path: packages/browser-client",
            publication.validate(self.root, self.payload),
        )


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
