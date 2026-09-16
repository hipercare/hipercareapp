import base64
import copy
import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import zipfile

import pytest
from operations_kit.distributions import inspect_wheel
from operations_kit.extraction import configuration, encoded, materialize, prepare, verify
from operations_kit.files import EvidenceError


@pytest.fixture
def source(tmp_path):
    component = tmp_path / "packages" / "public"
    component.mkdir(parents=True)
    (component / "pyproject.toml").write_text(
        '[project]\nname="public"\nversion="0.1.0"\nlicense="MIT"\ndependencies=[]\n'
    )
    (component / "LICENSE").write_text("Synthetic test license placeholder, not release evidence")
    (component / "source.py").write_text("VALUE = 1\n")
    private = tmp_path / "services" / "private"
    private.mkdir(parents=True)
    (private / "secret.py").write_text("private-only-sentinel")
    pub = tmp_path / "publication"
    pub.mkdir()
    (pub / "components.toml").write_text(
        'schema_version="1.0.0"\npublication_enabled=false\n'
        '[[components]]\nname="public"\npath="packages/public"\n'
        'visibility="intended-public"\nkind="python"\npublish=false\n'
        '[[components]]\nname="private"\npath="services/private"\n'
        'visibility="private"\nkind="python"\npublish=false\n'
    )
    spec = {
        "schema_version": "1.0.0",
        "publication_authorized": False,
        "profiles": {"local": ["public"]},
        "files": [
            {"component": "public", "path": f"packages/public/{name}"}
            for name in ("pyproject.toml", "LICENSE", "source.py")
        ],
    }
    (pub / "candidates.json").write_bytes(encoded(spec))
    return tmp_path


def change_spec(root, change):
    path = root / "publication/candidates.json"
    spec = json.loads(path.read_text())
    change(spec)
    path.write_bytes(encoded(spec))


def test_rehearsals_are_deterministic_private_and_independent_of_git_history(source):
    (source / ".git").mkdir()
    (source / ".git/config").write_text("synthetic-private-history-sentinel")
    (source / "packages/public/untracked-secret.env").write_text("not-selected-sentinel")
    first, report = materialize(source, "local")
    second, other = materialize(source, "local")
    assert first != second and report == other
    assert not report["history_included"] and not report["publication_authorized"]
    assert not report["secret_phi_absence_verified"] and not report["standalone_verified"]
    assert verify(source, first)["source_copy_verified"]
    assert not (first / ".git").exists() and not (first / "services").exists()
    assert not (first / "packages/public/untracked-secret.env").exists()
    assert 'members = ["packages/public"]' in (first / "pyproject.toml").read_text()
    assert first.stat().st_mode & 0o777 == 0o700


@pytest.mark.parametrize(
    "attack", ["private", "duplicate", "traversal", "absolute", "history", "publish", "binary"]
)
def test_malicious_allowlist_is_denied_before_copy(source, attack):
    def mutate(spec):
        if attack == "private":
            spec["files"].append({"component": "public", "path": "services/private/secret.py"})
        if attack == "duplicate":
            spec["files"].append(copy.deepcopy(spec["files"][0]))
        if attack in {"traversal", "absolute", "history", "binary"}:
            spec["files"][0]["path"] = {
                "traversal": "packages/public/../../services/private/secret.py",
                "absolute": "/outside",
                "history": "packages/public/.git/config",
                "binary": "packages/public/backup.sqlite3",
            }[attack]
        if attack == "publish":
            spec["publication_authorized"] = True

    change_spec(source, mutate)
    with pytest.raises(EvidenceError):
        materialize(source, "local")
    assert not (source / ".cache").exists()


@pytest.mark.parametrize(
    "attack", ["symlink", "hardlink", "binary", "oversize", "secret", "private_import"]
)
def test_unsafe_source_bytes_links_and_imports_are_denied(source, attack):
    path = source / "packages/public/source.py"
    if attack in {"symlink", "hardlink"}:
        path.unlink()
        if attack == "symlink":
            path.symlink_to(source / "services/private/secret.py")
        else:
            os.link(source / "services/private/secret.py", path)
    if attack == "binary":
        path.write_bytes(b"\0\xff")
    if attack == "oversize":
        path.write_bytes(b"x" * (2 * 1024 * 1024 + 1))
    if attack == "secret":
        path.write_text('KEY = "-----BEGIN ' + 'PRIVATE KEY-----"\n')
    if attack == "private_import":
        path.write_text("import hipercare_core\n")
    with pytest.raises(EvidenceError):
        prepare(source, "local")


@pytest.mark.parametrize(
    "attack", ["bytes", "extra", "missing", "mode", "history", "manifest", "source_drift"]
)
def test_copy_verification_rejects_tampering_and_source_drift(source, attack):
    destination, _ = materialize(source, "local")
    path = destination / "packages/public/source.py"
    if attack == "bytes":
        path.write_text("VALUE = 2\n")
    if attack == "extra":
        (destination / "unexpected.txt").write_text("extra")
    if attack == "missing":
        path.unlink()
    if attack == "mode":
        path.chmod(0o755)
    if attack == "history":
        (destination / ".git").mkdir()
    if attack == "manifest":
        manifest = destination / "candidate-manifest.json"
        report = json.loads(manifest.read_text())
        report["publication_authorized"] = True
        manifest.write_bytes(encoded(report))
    if attack == "source_drift":
        (source / "packages/public/source.py").write_text("VALUE = 2\n")
    with pytest.raises(EvidenceError):
        verify(source, destination)


def test_private_dependencies_missing_notices_and_workspace_escape_denied(source):
    path = source / "packages/public/pyproject.toml"
    original = path.read_text()
    for payload in (
        original.replace("dependencies=[]", 'dependencies=["private"]'),
        original.replace('license="MIT"', 'license="Apache-2.0"'),
        original + '[tool.uv.sources]\nprivate={path="../../services/private"}\n',
    ):
        path.write_text(payload)
        with pytest.raises(EvidenceError):
            prepare(source, "local")


def test_candidate_destination_is_new_owned_and_not_symlinked(source, tmp_path_factory):
    outside = tmp_path_factory.mktemp("operator-target")
    (source / ".cache").symlink_to(outside, target_is_directory=True)
    with pytest.raises(EvidenceError):
        materialize(source, "local")
    assert list(outside.iterdir()) == []
    with pytest.raises(EvidenceError):
        verify(source, outside)


def test_unknown_profile_and_cli_errors_do_not_echo_private_input(source):
    with pytest.raises(EvidenceError):
        prepare(source, "private-input-sentinel")
    result = subprocess.run(  # noqa: S603 - fixed local module, synthetic test arguments
        [
            sys.executable,
            "-m",
            "operations_kit",
            "extraction-plan",
            "--root",
            str(source),
            "--profile",
            "private-input-sentinel",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1 and result.stderr == ""
    assert "private-input-sentinel" not in result.stdout


def test_configuration_remains_read_only(source):
    spec, components, inputs = configuration(source)
    assert spec["publication_authorized"] is False
    assert set(components) == {"public", "private"}
    assert len(inputs) == 2 and all(len(value) == 64 for value in inputs.values())
    assert not (source / ".cache").exists()


def wheel_fixture(source, attack=None):
    prefix = "public-0.1.0.dist-info/"
    entries = {
        "public/__init__.py": b"VALUE = 1\n",
        prefix + "METADATA": (
            b"Metadata-Version: 2.4\nName: public\nVersion: 0.1.0\nLicense-Expression: MIT\n"
        ),
        prefix + "WHEEL": b"Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        prefix + "licenses/LICENSE": (source / "packages/public/LICENSE").read_bytes(),
    }
    if attack == "private":
        entries["hipercare_core/__init__.py"] = b"# private\n"
    if attack == "tests":
        entries["public/tests/synthetic_backend.py"] = b"# not for installed wheel\n"
    if attack == "path":
        entries["../outside"] = b"# not extracted\n"
    if attack == "license":
        entries[prefix + "licenses/LICENSE"] = b"replaced license"
    if attack == "version":
        entries[prefix + "METADATA"] = entries[prefix + "METADATA"].replace(b"0.1.0", b"9.9.9")
    if attack == "dependency":
        entries[prefix + "METADATA"] += b"Requires-Dist: hipercare-core\n"
    if attack == "ambiguous":
        entries[prefix + "METADATA"] += b"Name: other\n"
    record = io.StringIO()
    writer = csv.writer(record, lineterminator="\n")
    for path, content in entries.items():
        hashed = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).rstrip(b"=").decode()
        writer.writerow([path, "sha256=" + hashed, len(content)])
    writer.writerow([prefix + "RECORD", "", ""])
    entries[prefix + "RECORD"] = record.getvalue().encode()
    if attack == "integrity":
        entries["public/__init__.py"] = b"CHANGED = True\n"
    path = source / "synthetic.whl"
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in entries.items():
            archive.writestr(name, content)
    return path


def test_wheel_inspection_proves_only_record_and_notice_integrity(source):
    report = inspect_wheel(source, "local", wheel_fixture(source))
    assert report["record_integrity_verified"] and report["source_notices_preserved"]
    assert not report["signature_verified"] and not report["publication_authorized"]
    assert not report["dependency_scan_executed"] and not report["secret_phi_absence_verified"]


@pytest.mark.parametrize(
    "attack",
    ["private", "tests", "path", "license", "version", "dependency", "integrity", "ambiguous"],
)
def test_unsafe_or_drifted_wheel_is_denied_without_extracting(source, attack):
    with pytest.raises(EvidenceError):
        inspect_wheel(source, "local", wheel_fixture(source, attack))
    assert not (source / ".cache").exists()


def test_javascript_local_dependency_and_unapproved_package_flags_deny(source):
    inventory = source / "publication/components.toml"
    inventory.write_text(inventory.read_text().replace('kind="python"', 'kind="javascript"', 1))
    change_spec(source, lambda spec: spec["files"][0].update(path="packages/public/package.json"))
    metadata = {"name": "public", "version": "0.1.0", "license": "MIT", "private": True}
    path = source / "packages/public/package.json"
    for override in (
        {"private": False},
        {"dependencies": {"dependency": "file:../../services/private"}},
        {"dependencies": {"dependency": "https://unapproved.invalid/archive.tgz"}},
    ):
        path.write_text(json.dumps({**metadata, **override}))
        with pytest.raises(EvidenceError):
            prepare(source, "local")
    path.write_text(json.dumps(metadata))
    assert prepare(source, "local")[0]["publication_authorized"] is False


def test_actual_environment_files_and_private_profiles_deny(source):
    change_spec(
        source,
        lambda spec: spec["files"].append(
            {"component": "public", "path": "packages/public/development.env"}
        ),
    )
    with pytest.raises(EvidenceError):
        prepare(source, "local")
    change_spec(source, lambda spec: spec["profiles"].update(local=["private"]))
    with pytest.raises(EvidenceError):
        prepare(source, "local")
