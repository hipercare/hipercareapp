"""Explicit local source rehearsals. No Git history, repository creation or publication."""

import hashlib
import json
import os
import re
import stat
import tempfile
import tomllib
from pathlib import Path, PurePosixPath

from .files import EvidenceError, safe_file
from .source_scan import PRIVATE_PACKAGES, dependency_name, normalized, scan_source

SPEC = "publication/candidates.json"
INVENTORY = "publication/components.toml"
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
GENERATED_NAMES = {"pyproject.toml", "CANDIDATE.md", "candidate-manifest.json"}
GATES = (
    "candidate-selection-and-ownership",
    "license-contributor-name-clearance",
    "manual-source-data-and-history-review",
    "independent-secret-and-dependency-scans",
    "locked-standalone-builds-and-runtime",
    "signed-release-and-destination-approval",
    "canonical-ownership-and-upgrade-parity",
)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def relative_path(value):
    if (
        type(value) is not str
        or not value
        or "\\" in value
        or PurePosixPath(value).is_absolute()
        or str(PurePosixPath(value)) != value
        or any(
            part in {".", "..", ".git", ".hg", ".svn", "node_modules", "__pycache__"}
            for part in value.split("/")
        )
        or any(ord(character) < 32 for character in value)
    ):
        raise EvidenceError("invalid_candidate_path")
    return value


def read_source(root, relative):
    relative_path(relative)
    path = safe_file(root, relative)
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise EvidenceError("special_or_hardlinked_source_denied")
    with path.open("rb") as stream:
        raw = stream.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise EvidenceError("candidate_file_limit")
    return raw, 0o755 if info.st_mode & 0o111 else 0o644


def configuration(root):
    spec_raw, _ = read_source(root, SPEC)
    inventory_raw, _ = read_source(root, INVENTORY)
    from .files import reject_constant, unique_object

    spec = json.loads(spec_raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
    inventory = tomllib.loads(inventory_raw.decode())
    if (
        set(spec) != {"schema_version", "publication_authorized", "profiles", "files"}
        or spec["schema_version"] != "1.0.0"
        or spec["publication_authorized"] is not False
        or inventory.get("publication_enabled") is not False
        or type(spec["profiles"]) is not dict
        or not spec["profiles"]
        or type(spec["files"]) is not list
        or not 1 <= len(spec["files"]) <= 2000
    ):
        raise EvidenceError("invalid_extraction_configuration")
    components = {}
    for entry in inventory["components"]:
        name = normalized(entry["name"])
        if entry["publish"] is not False or name in components:
            raise EvidenceError("publication_or_duplicate_component_denied")
        relative_path(entry["path"])
        components[name] = entry
    for name, members in spec["profiles"].items():
        if (
            not re.fullmatch(r"[a-z][a-z0-9-]{1,39}", name)
            or type(members) is not list
            or not members
            or len(members) != len(set(members))
            or any(
                member not in components or components[member]["visibility"] != "intended-public"
                for member in members
            )
        ):
            raise EvidenceError("invalid_local_profile")
    seen = set()
    for entry in spec["files"]:
        if type(entry) is not dict or set(entry) != {"component", "path"}:
            raise EvidenceError("invalid_file_allowlist")
        path = relative_path(entry["path"])
        if path.casefold() in seen or path in GENERATED_NAMES:
            raise EvidenceError("duplicate_candidate_path")
        seen.add(path.casefold())
        # The most specific inventoried root owns a file, even below a public parent.
        owners = [item for item in components.values() if path.startswith(item["path"] + "/")]
        owner = max(owners, key=lambda item: len(item["path"]), default=None)
        if (
            owner is None
            or normalized(owner["name"]) != entry["component"]
            or owner["visibility"] != "intended-public"
        ):
            raise EvidenceError("private_or_unclassified_source_denied")
        basename = PurePosixPath(path).name
        if (
            (basename.startswith(".env") and basename != ".env.example")
            or basename.endswith(".env")
            or any(
                part in {".venv", ".cache", ".pytest_cache", "dist", "build"}
                for part in PurePosixPath(path).parts
            )
            or PurePosixPath(path).suffix.lower()
            in {
                ".pem",
                ".key",
                ".p12",
                ".db",
                ".sqlite3",
                ".dump",
                ".zip",
                ".pdf",
                ".png",
                ".jpg",
                ".pyc",
                ".whl",
                ".gz",
                ".csv",
            }
        ):
            raise EvidenceError("sensitive_or_binary_path_denied")
    return spec, components, {SPEC: digest(spec_raw), INVENTORY: digest(inventory_raw)}


def package_metadata(component, contents, selected, components):
    if component["kind"] == "source":
        return None
    python = component["kind"] == "python"
    path = component["path"] + ("/pyproject.toml" if python else "/package.json")
    if path not in contents:
        raise EvidenceError("package_metadata_missing")
    raw = contents[path][0].decode()
    metadata = tomllib.loads(raw) if python else json.loads(raw)
    project = metadata["project"] if python else metadata
    if project["name"] != component["name"] or not project.get("license"):
        raise EvidenceError("package_identity_or_license_missing")
    for notice in ["LICENSE", "NOTICE"] if project["license"] == "Apache-2.0" else ["LICENSE"]:
        if component["path"] + "/" + notice not in contents:
            raise EvidenceError("required_license_or_notice_missing")
    dependencies = list(project.get("dependencies", []))
    if python:
        for group in project.get("optional-dependencies", {}).values():
            dependencies.extend(group)
        for group in metadata.get("dependency-groups", {}).values():
            dependencies.extend(group)
        sources = metadata.get("tool", {}).get("uv", {}).get("sources", {})
        for name, source in sources.items():
            if source != {"workspace": True} or normalized(name) not in selected:
                raise EvidenceError("external_or_missing_workspace_source")
    else:
        if project.get("private") is not True:
            raise EvidenceError("javascript_publication_guard_missing")
        for group in (
            "dependencies",
            "devDependencies",
            "peerDependencies",
            "optionalDependencies",
        ):
            for value in project.get(group, {}).values():
                if not isinstance(value, str) or any(
                    marker in value for marker in (":", "/", "@", "\\")
                ):
                    raise EvidenceError("javascript_non_registry_dependency")
        for group in ("devDependencies", "peerDependencies", "optionalDependencies"):
            dependencies.extend(project.get(group, {}))
    for dependency in dependencies:
        name = dependency_name(dependency)
        if name in PRIVATE_PACKAGES or (name in components and name not in selected):
            raise EvidenceError("private_or_missing_dependency")
    return {
        "name": project["name"],
        "version": project["version"],
        "license": project["license"],
        "dependencies_resolved": False,
    }


def prepare(root, profile):
    spec, components, inputs = configuration(root)
    if profile not in spec["profiles"]:
        raise EvidenceError("unknown_local_profile")
    selected = spec["profiles"][profile]
    contents, total = {}, 0
    for item in spec["files"]:
        if item["component"] not in selected:
            continue
        raw, mode = read_source(root, item["path"])
        scan_source(item["path"], raw)
        total += len(raw)
        if total > MAX_TOTAL_BYTES:
            raise EvidenceError("candidate_total_limit")
        contents[item["path"]] = (raw, mode)
    distributions = []
    for name in selected:
        if not any(item["component"] == name for item in spec["files"]):
            raise EvidenceError("empty_selected_component")
        metadata = package_metadata(components[name], contents, selected, components)
        if metadata:
            distributions.append(metadata)
    members = [
        components[name]["path"] for name in selected if components[name]["kind"] == "python"
    ]
    workspace = (
        "[tool.uv.workspace]\nmembers = " + json.dumps(members) + "\n"
        '[dependency-groups]\ndev = ["pytest>=8.4,<9", "pytest-django>=4.11,<5", '
        '"hypothesis>=6.140,<7"]\n'
    ).encode()
    contents["pyproject.toml"] = (workspace, 0o644)
    contents["CANDIDATE.md"] = (
        b"# Private local extraction rehearsal\n\n"
        b"Not approved for release. No Git history or remote repository is included.\n"
        b"Original licenses/notices remain binding; pending licenses are not changed.\n"
        b"Source hashes and heuristic checks do not prove absence of PHI/secrets.\n"
        b"No dependency resolution, official conformance or clinical approval is implied.\n",
        0o644,
    )
    report = {
        "schema_version": "1.0.0",
        "classification": "private-local-rehearsal",
        "profile": profile,
        "publication_authorized": False,
        "history_included": False,
        "secret_phi_absence_verified": False,
        "standalone_verified": False,
        "inputs": inputs,
        "components": selected,
        "distributions": distributions,
        "gates": {gate: "not-verified" for gate in GATES},
        "files": [
            {"path": name, "sha256": digest(raw), "bytes": len(raw), "mode": mode}
            for name, (raw, mode) in sorted(contents.items())
        ],
    }
    return report, contents


def materialize(root, profile):
    root = Path(root).resolve(strict=True)
    report, contents = prepare(root, profile)
    parent = root
    for name in (".cache", "publication-rehearsals"):
        parent = parent / name
        if parent.is_symlink():
            raise EvidenceError("unsafe_candidate_destination")
        parent.mkdir(exist_ok=True, mode=0o700)
    destination = Path(tempfile.mkdtemp(prefix="candidate-", dir=parent))
    # Preflight all bytes before any copy; never follow source symlinks or copy a tree/history.
    # If writing fails, retain only this incomplete owned directory for inspection; never delete
    # an operator target or claim completion. The manifest is written last.
    for relative, (raw, mode) in contents.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        os.chmod(target, mode)
    (destination / "candidate-manifest.json").write_bytes(encoded(report))
    return destination, report


def verify(root, destination):
    root = Path(root).resolve(strict=True)
    destination = Path(destination)
    if not destination.is_absolute():
        destination = root / destination
    expected_parent = root / ".cache" / "publication-rehearsals"
    if destination.parent != expected_parent or not re.fullmatch(
        r"candidate-[a-z0-9_]+", destination.name
    ):
        raise EvidenceError("unowned_candidate_destination")
    if any(path.is_symlink() for path in (root / ".cache", expected_parent, destination)):
        raise EvidenceError("unsafe_candidate_destination")
    raw, _ = read_source(destination, "candidate-manifest.json")
    actual = json.loads(raw)
    report, contents = prepare(root, actual["profile"])
    if actual != report or raw != encoded(report):
        raise EvidenceError("candidate_manifest_or_source_drift")
    expected = {*contents, "candidate-manifest.json"}
    found = set()
    for path in destination.rglob("*"):
        if path.is_symlink():
            raise EvidenceError("candidate_symlink_denied")
        if not path.is_dir():
            relative = path.relative_to(destination).as_posix()
            found.add(relative)
            if relative not in expected:
                raise EvidenceError("unlisted_candidate_file")
            if relative in contents and read_source(destination, relative) != contents[relative]:
                raise EvidenceError("candidate_bytes_or_mode_drift")
        elif path.name == ".git":
            raise EvidenceError("candidate_history_denied")
    if found != expected:
        raise EvidenceError("candidate_file_missing")
    return {
        "schema_version": "1.0.0",
        "source_copy_verified": True,
        "publication_authorized": False,
    }
