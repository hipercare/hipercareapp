#!/usr/bin/env python3
from __future__ import annotations

import ast
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EHRFIRE_ROOT = ROOT / "projects" / "ehrfire"
ACCESS_ROOT = ROOT / "extensions" / "ehrfire_access"
GENERATOR_ROOT = ROOT / "packages" / "pydantic-djmodel"
KERNEL_INTERNALS = (
    "ehrfire_core.fhir_store.models",
    "ehrfire_core.fhir_store.integrity",
    "ehrfire_core.fhir_store.references",
    "ehrfire_core.fhir_store.relationships",
    "ehrfire_core.fhir_store.validation",
    "ehrfire_core.fhir_store.projections",
    "ehrfire_core.fhir_store.outbox",
    "ehrfire_core.authorization.scope",
)


def imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
            modules.update(
                f"{node.module}.{alias.name}" for alias in node.names if alias.name != "*"
            )
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            function = node.func
            name = (
                function.attr
                if isinstance(function, ast.Attribute)
                else function.id
                if isinstance(function, ast.Name)
                else None
            )
            if name in {"import_module", "__import__"} and isinstance(node.args[0].value, str):
                modules.add(node.args[0].value)
    return modules


def check_imports(root: Path, forbidden: tuple[str, ...]) -> list[str]:
    failures: list[str] = []
    for path in sorted(root.rglob("*.py")):
        for module in imported_modules(path):
            if any(module == prefix or module.startswith(f"{prefix}.") for prefix in forbidden):
                failures.append(f"{path.relative_to(ROOT)} imports forbidden module {module}")
    return failures


def check_typescript_imports(root: Path) -> list[str]:
    failures: list[str] = []
    for suffix in ("*.ts", "*.tsx", "package.json"):
        for path in sorted(root.rglob(suffix)):
            if "@hipercare/" in path.read_text(encoding="utf-8"):
                failures.append(
                    f"{path.relative_to(ROOT)} references the proprietary package namespace"
                )
    return failures


def project_dependencies(path: Path) -> tuple[str, ...]:
    payload = tomllib.loads(path.read_text(encoding="utf-8"))
    project = payload.get("project", {})
    values = list(project.get("dependencies", []))
    optional = project.get("optional-dependencies", {})
    if isinstance(optional, dict):
        for dependencies in optional.values():
            if isinstance(dependencies, list):
                values.extend(dependencies)
    return tuple(value.lower() for value in values if isinstance(value, str))


def main() -> int:
    failures: list[str] = []
    for required_root in (EHRFIRE_ROOT, GENERATOR_ROOT):
        if not required_root.is_dir():
            relative_root = required_root.relative_to(ROOT)
            failures.append(f"Required open-source root is missing: {relative_root}")
    failures.extend(
        check_imports(
            ROOT / "packages" / "pipeline-sdk",
            ("django", "ehrfire_core", "ehrfire_api", "hipercare", "hipercare_core", "hiperhealth"),
        )
    )
    failures.extend(
        check_imports(
            EHRFIRE_ROOT,
            ("hipercare", "hipercare_ai", "hipercare_core", "pipeline_sdk", "operations_kit"),
        )
    )
    failures.extend(
        check_imports(
            EHRFIRE_ROOT / "packages" / "security",
            (
                "ehrfire_core",
                "ehrfire_api",
                "ehrfire_access",
                "ehrfire_fhir_r5",
                "hipercare_access_policies",
                "hipercare_ehrfire",
                "fhir",
                "hiperhealth",
            ),
        )
    )
    failures.extend(
        check_imports(
            ROOT / "packages" / "operations-kit",
            (
                "django",
                "ehrfire_core",
                "ehrfire_api",
                "ehrfire_fhir_r5",
                "hipercare",
                "hipercare_core",
                "hiperhealth",
                "requests",
                "httpx",
            ),
        )
    )
    failures.extend(check_typescript_imports(EHRFIRE_ROOT))
    failures.extend(check_typescript_imports(ROOT / "packages" / "ehrfire-client"))
    failures.extend(
        check_imports(
            EHRFIRE_ROOT / "packages" / "client",
            ("django", "ehrfire_core", "ehrfire_api", "ehrfire_access"),
        )
    )
    failures.extend(
        check_imports(
            GENERATOR_ROOT,
            (
                "emr_api",
                "emr_core",
                "emr_fhir_r5",
                "ehrfire_api",
                "ehrfire_core",
                "ehrfire_fhir_r5",
                "fhir",
                "hipercare",
                "hipercare_core",
            ),
        )
    )
    for pyproject in sorted(EHRFIRE_ROOT.rglob("pyproject.toml")):
        for dependency in project_dependencies(pyproject):
            if dependency.startswith("hipercare"):
                failures.append(
                    f"{pyproject.relative_to(ROOT)} has proprietary dependency {dependency}"
                )
    failures.extend(
        check_imports(
            ACCESS_ROOT,
            (
                "hipercare",
                "hipercare_core",
                "hipercare_ehrfire",
                "hipercare_access_policies",
                "ehrfire_core.fhir_store.models",
            ),
        )
    )
    # Integration tests may exercise public repository/HTTP compositions. Runtime
    # access code must use the minimal evidence interface, not chart services/API.
    failures.extend(
        check_imports(ACCESS_ROOT / "src", ("ehrfire_core.fhir_store.services", "ehrfire_api"))
    )
    failures.extend(
        check_imports(
            EHRFIRE_ROOT, ("ehrfire_access", "hipercare_access_policies", "hipercare_ehrfire")
        )
    )
    failures.extend(
        check_imports(
            ROOT / "services" / "pipeline",
            ("ehrfire_core", "ehrfire_api", "ehrfire_access", "hipercare_ehrfire"),
        )
    )
    failures.extend(
        check_imports(
            ROOT / "services" / "ehrfire", ("hipercare", "hipercare_core", "hipercare_ai_worker")
        )
    )
    failures.extend(
        check_imports(
            ROOT / "extensions" / "hipercare_access_policies",
            ("hipercare", "hipercare_core", "ehrfire_core.fhir_store.models"),
        )
    )
    for root in (
        ACCESS_ROOT,
        ROOT / "extensions" / "hipercare_access_policies",
        ROOT / "services" / "ehrfire" / "src",
        EHRFIRE_ROOT / "apps" / "api" / "src",
    ):
        failures.extend(check_imports(root, KERNEL_INTERNALS))
    for root in (EHRFIRE_ROOT, ACCESS_ROOT):
        failures.extend(
            check_imports(root, ("fhir.resources.R4", "fhir.resources.R4B", "fhir.resources.STU3"))
        )
    failures.extend(
        check_imports(EHRFIRE_ROOT / "apps" / "api" / "src", ("ehrfire_core.fhir_store.models",))
    )
    for path in (ROOT / ".github" / "workflows").glob("*.yml"):
        source = path.read_text()
        if any(
            token in source
            for token in (
                "push: true",
                "packages: write",
                "contents: write",
                "pypa/gh-action-pypi-publish",
                "pnpm publish",
                "npm publish",
                "uv publish",
                "git push --mirror",
            )
        ):
            failures.append(f"Publication automation is not authorized: {path.name}")
    for failure in failures:
        print(failure, file=sys.stderr)
    if failures:
        return 1
    print("Open-source dependency boundaries are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
