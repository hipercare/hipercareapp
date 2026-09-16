import copy
import hashlib
import json
import subprocess
import sys
from uuid import uuid4

import pytest
from operations_kit.files import EvidenceError, file_hash, read_json, safe_file
from operations_kit.readiness import readiness_report
from operations_kit.recovery import COMPONENTS, compare_recovery


def inventory(tmp_path):
    value = {
        "schema_version": "1.0.0",
        "classification": "synthetic-only",
        "barrier_id": str(uuid4()),
        "components": {},
    }
    for key in COMPONENTS:
        name = str(uuid4()) + ".artifact"
        content = b"synthetic-only inventory fixture; not an encrypted backup"
        (tmp_path / name).write_bytes(content)
        value["components"][key] = {
            "records": 1,
            "logical_sha256": "a" * 64,
            "artifact": name,
            "artifact_sha256": hashlib.sha256(content).hexdigest(),
        }
    return value


def source_tree(tmp_path):
    """Package tests do not require a HiPerCare checkout or external repository."""
    (tmp_path / "pyproject.toml").write_text('[tool.uv.workspace]\nmembers = ["component"]\n')
    component = tmp_path / "component"
    component.mkdir()
    (component / "pyproject.toml").write_text('[project]\nname = "synthetic"\nversion = "0.1.0"\n')
    docker = tmp_path / "infra" / "docker"
    docker.mkdir(parents=True)
    for name in ("ehrfire-api", "pipeline-api", "pipeline-worker", "web"):
        (docker / f"{name}.Dockerfile").write_text("FROM synthetic:1 AS base\nFROM base AS app\n")
    return tmp_path


def test_complete_recovery_matches_without_claiming_crypto_restore_or_approval(tmp_path):
    before = inventory(tmp_path)
    report = compare_recovery(before, copy.deepcopy(before), tmp_path)
    assert report["inventory_match"] and report["artifact_integrity_verified"]
    assert not report["encryption_verified"] and not report["database_restore_verified"]
    assert not report["quiescence_verified"] and not report["release_authorized"]


@pytest.mark.parametrize(
    "failure",
    [
        "missing",
        "extra",
        "class",
        "bool_count",
        "digest",
        "barrier",
        "barrier_type",
        "drift",
        "corruption",
        "traversal",
        "symlink",
    ],
)
def test_partial_forged_corrupt_or_unsafe_recovery_denies(tmp_path, failure):
    before = inventory(tmp_path)
    after = copy.deepcopy(before)
    component = after["components"]["ehrfire-versions"]
    if failure == "missing":
        del after["components"]["object-inventory"]
    if failure == "extra":
        after["patient"] = "forbidden"
    if failure == "class":
        after["classification"] = "production"
    if failure == "bool_count":
        component["records"] = True
    if failure == "digest":
        component["logical_sha256"] = "wrong"
    if failure == "barrier":
        after["barrier_id"] = str(uuid4())
    if failure == "barrier_type":
        after["barrier_id"] = {"untrusted": "not-an-identifier"}
    if failure == "drift":
        component["logical_sha256"] = "b" * 64
    if failure == "corruption":
        (tmp_path / component["artifact"]).write_text("changed")
    if failure == "traversal":
        component["artifact"] = "../outside"
    if failure == "symlink":
        target = tmp_path / component["artifact"]
        other = tmp_path / "target"
        target.rename(other)
        target.symlink_to(other)
    with pytest.raises(EvidenceError):
        compare_recovery(before, after, tmp_path)


def test_json_duplicate_nonfinite_and_byte_limits_are_rejected(tmp_path):
    path = tmp_path / "report.json"
    for content in ['{"a":1,"a":2}', '{"count":NaN}', '"' + "x" * 65536 + '"']:
        path.write_text(content)
        with pytest.raises(EvidenceError):
            read_json(path)
    path.write_text("{}")
    assert read_json(path) == {}
    with pytest.raises(EvidenceError):
        file_hash(path, max_bytes=1)
    with pytest.raises(EvidenceError):
        safe_file(tmp_path, "../outside")


def test_source_inventory_does_not_turn_presence_into_scan_or_release_evidence(tmp_path):
    root = source_tree(tmp_path)
    report = readiness_report(root)
    assert report["schema_version"] == "1.0.0"
    assert not report["release_authorized"] and not report["sbom_generated"]
    assert not report["signature_verified"] and not report["vulnerability_scan_executed"]
    assert set(report["controls"].values()) == {"not-verified"}
    assert all(not item["dependencies_resolved"] for item in report["distributions"])
    assert len(report["base_images"]) == 4


def test_readiness_cli_always_exits_unapproved_and_emits_no_environment_secrets(tmp_path):
    root = source_tree(tmp_path)
    result = subprocess.run(  # noqa: S603 - fixed module/argv, no shell or operator target
        [sys.executable, "-m", "operations_kit", "readiness", "--root", str(root)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 2
    assert json.loads(result.stdout)["release_authorized"] is False
    assert "PASSWORD" not in result.stdout


def test_invalid_recovery_cli_has_no_traceback_or_input_echo(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps({"private-input-marker": {"invalid": True}}))
    result = subprocess.run(  # noqa: S603 - fixed module/argv and disposable synthetic file
        [
            sys.executable,
            "-m",
            "operations_kit",
            "compare-recovery",
            "--before",
            str(path),
            "--after",
            str(path),
            "--artifacts",
            str(tmp_path),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 1 and result.stderr == ""
    assert json.loads(result.stdout)["error_code"] == "evidence_check_failed"
    assert "private-input-marker" not in result.stdout
