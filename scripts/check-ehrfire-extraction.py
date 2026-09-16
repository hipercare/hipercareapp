#!/usr/bin/env python3
"""Run dependency-free smoke checks on extraction-ready open-source trees."""

from __future__ import annotations

import compileall
import json
import shutil
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_TREES = (
    ROOT / "packages" / "pydantic-djmodel",
    ROOT / "projects" / "ehrfire",
    ROOT / "apps" / "ehrfire-web",
    ROOT / "extensions" / "ehrfire_access",
)
EHRFIRE_PYTHON_DISTRIBUTIONS = {
    "ehrfire-api",
    "ehrfire-client",
    "ehrfire-security",
    "ehrfire-core",
    "ehrfire-fhir-r5",
}


def project_name(metadata: Path) -> str:
    project = tomllib.loads(metadata.read_text(encoding="utf-8")).get("project", {})
    name = project.get("name") if isinstance(project, dict) else None
    if not isinstance(name, str):
        raise ValueError(f"Python project has no name: {metadata}")
    return name


def package_name(metadata: Path) -> str:
    package = json.loads(metadata.read_text(encoding="utf-8"))
    name = package.get("name") if isinstance(package, dict) else None
    if not isinstance(name, str):
        raise ValueError(f"JavaScript package has no name: {metadata}")
    return name


def check_ehrfire_identity(destination: Path) -> None:
    python_names = {project_name(path) for path in destination.rglob("pyproject.toml")}
    if python_names != EHRFIRE_PYTHON_DISTRIBUTIONS:
        raise ValueError(f"Unexpected EHRFire Python distributions: {sorted(python_names)}")
    if list(destination.rglob("package.json")):
        raise ValueError("Backend extraction unexpectedly depends on a frontend workspace")


def check_tree(source: Path, destination: Path) -> None:
    if source.is_symlink():
        raise ValueError(f"Extraction root cannot be a symlink: {source}")
    for path in source.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Source project contains a symlink: {path}")
    shutil.copytree(
        source,
        destination,
        symlinks=False,
        ignore=shutil.ignore_patterns(
            "__pycache__", ".pytest_cache", ".venv", "node_modules", "dist", "build"
        ),
    )
    for path in destination.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Extracted project contains a symlink: {path}")
    for metadata in destination.rglob("pyproject.toml"):
        project = tomllib.loads(metadata.read_text(encoding="utf-8")).get("project", {})
        if not isinstance(project, dict) or not project.get("license"):
            raise ValueError(f"Python project has no license expression: {metadata}")
        if not (metadata.parent / "LICENSE").is_file():
            raise ValueError(f"Python distribution has no license file: {metadata.parent}")
        if project.get("license") == "Apache-2.0" and not (metadata.parent / "NOTICE").is_file():
            raise ValueError(f"Apache-2.0 distribution has no NOTICE: {metadata.parent}")
    for metadata in destination.rglob("package.json"):
        package = json.loads(metadata.read_text(encoding="utf-8"))
        if not isinstance(package, dict) or not package.get("license"):
            raise ValueError(f"JavaScript package has no license expression: {metadata}")
        if package.get("license") == "Apache-2.0":
            if not (metadata.parent / "LICENSE").is_file():
                raise ValueError(
                    f"Apache-2.0 JavaScript distribution has no LICENSE: {metadata.parent}"
                )
            if not (metadata.parent / "NOTICE").is_file():
                raise ValueError(
                    f"Apache-2.0 JavaScript distribution has no NOTICE: {metadata.parent}"
                )
    if not compileall.compile_dir(destination, quiet=1):
        raise ValueError(f"Python compilation failed in extracted tree: {source}")
    if source.name == "ehrfire":
        check_ehrfire_identity(destination)


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="ehrfire-extraction-") as temporary:
        target = Path(temporary)
        for source in SOURCE_TREES:
            check_tree(source, target / source.name)
    print("Open-source trees pass extraction smoke checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
