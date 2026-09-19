#!/usr/bin/env python3
"""Offline, fail-closed component manifest and dependency-direction validation."""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def normalized(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def dependencies(metadata: Path) -> tuple[str, list[str]]:
    if metadata.name == "package.json":
        p = json.loads(metadata.read_text())
        names = [
            name
            for group in ("dependencies", "devDependencies", "peerDependencies")
            for name in p.get(group, {})
        ]
        return p["name"], names
    p = tomllib.loads(metadata.read_text())["project"]
    deps = list(p.get("dependencies", []))
    for values in p.get("optional-dependencies", {}).values():
        deps.extend(values)
    return p["name"], [re.split(r"[\[<>=!~; @]", item, maxsplit=1)[0] for item in deps]


def validate_python_workspace(metadata: dict, components: list[dict]) -> list[str]:
    """Require every inventoried Python package as an editable local dependency."""
    workspace = metadata
    for key in ("tool", "poetry", "group", "workspace"):
        workspace = workspace.get(key, {}) if isinstance(workspace, dict) else {}
    error = ["Poetry workspace and component inventory differ"]
    if not isinstance(workspace, dict) or workspace.get("optional", False) is not False:
        return error
    entries = workspace.get("dependencies", {})
    if not isinstance(entries, dict):
        return error
    actual = {}
    for name, value in entries.items():
        if (
            not isinstance(name, str)
            or not isinstance(value, dict)
            or set(value) != {"path", "develop"}
            or not isinstance(value["path"], str)
            or value["develop"] is not True
            or normalized(name) in actual
        ):
            return error
        actual[normalized(name)] = value["path"]
    expected = {normalized(c["name"]): c["path"] for c in components if c["kind"] == "python"}
    return [] if actual == expected else error


def validate(root: Path, payload: dict) -> list[str]:
    errors = []
    if set(payload) != {"schema_version", "publication_enabled", "components"}:
        errors.append("Unknown/missing manifest fields")
    if payload.get("schema_version") != "1.0.0" or payload.get("publication_enabled") is not False:
        errors.append("Publication is not authorized")
    components = payload.get("components", [])
    if not isinstance(components, list) or not components:
        return [*errors, "Component inventory is required"]
    by_name = {}
    by_path = {}
    for c in components:
        if not isinstance(c, dict) or set(c) != {"name", "path", "visibility", "kind", "publish"}:
            errors.append("Invalid component shape")
            continue
        if not all(isinstance(c[k], str) and c[k] for k in ("name", "path", "visibility", "kind")):
            errors.append("Component identifiers must be strings")
            continue
        path = root / c["path"]
        if (
            not path.resolve().is_relative_to(root.resolve())
            or path.is_symlink()
            or not path.is_dir()
            or ".." in Path(c["path"]).parts
            or Path(c["path"]).is_absolute()
        ):
            errors.append(f"Invalid component path: {c['path']}")
        if c["publish"] is not False:
            errors.append(f"Publication not authorized: {c['name']}")
        if c["visibility"] not in {"private", "intended-public", "undecided"}:
            errors.append(f"Invalid visibility: {c['name']}")
        if c["kind"] not in {"python", "javascript", "source"}:
            errors.append(f"Invalid component kind: {c['name']}")
        if c["kind"] in {"python", "javascript"} and path.is_dir():
            for child in path.rglob("*"):
                # pnpm dependency links are installed artifacts, not package source.
                # Check the node_modules entry itself; only its contents are excluded.
                if "node_modules" in child.relative_to(path).parts[:-1]:
                    continue
                if child.is_symlink():
                    errors.append(f"Package contains a symlink: {c['path']}")
        key = normalized(c["name"])
        if key in by_name or c["path"] in by_path:
            errors.append(f"Duplicate component: {c['name']}")
        by_name[key] = c
        by_path[c["path"]] = c
    found = set()
    for base in ("projects", "extensions", "services", "apps", "packages"):
        for filename in ("pyproject.toml", "package.json"):
            for p in (root / base).rglob(filename):
                if any(part in {"node_modules", ".venv", "dist", "build"} for part in p.parts):
                    continue
                relative = p.parent.relative_to(root).as_posix()
                found.add(relative)
                c = by_path.get(relative)
                if c is None:
                    errors.append(f"Unclassified package: {relative}")
                    continue
                name, deps = dependencies(p)
                if name != c["name"] or c["kind"] != (
                    "python" if filename == "pyproject.toml" else "javascript"
                ):
                    errors.append(f"Metadata mismatch: {relative}")
                if (
                    filename == "package.json"
                    and json.loads(p.read_text()).get("private") is not True
                ):
                    errors.append(f"JavaScript publication guard missing: {relative}")
                for dependency in deps:
                    target = by_name.get(normalized(dependency))
                    if target is None:
                        continue  # third-party dependency/license review is a separate gate
                    if (
                        c["visibility"] == "intended-public"
                        and target["visibility"] != "intended-public"
                    ):
                        errors.append(f"Public dependency violation: {name} -> {dependency}")
                    if c["visibility"] == "undecided" and target["visibility"] == "private":
                        errors.append(
                            f"Undecided component consumes private code: {name} -> {dependency}"
                        )
    for c in by_path.values():
        if c["kind"] in {"python", "javascript"} and c["path"] not in found:
            errors.append(f"Missing package metadata: {c['path']}")
    metadata = root / "pyproject.toml"
    if metadata.exists():
        errors.extend(
            validate_python_workspace(tomllib.loads(metadata.read_text()), list(by_path.values()))
        )
    return errors


def main() -> int:
    try:
        payload = tomllib.loads((ROOT / "publication/components.toml").read_text())
        errors = validate(ROOT, payload)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        errors = [f"Invalid publication manifest: {type(exc).__name__}"]
    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print("Component inventory and publication-denial controls are valid.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
