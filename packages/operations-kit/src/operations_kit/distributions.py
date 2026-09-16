"""Read-only wheel inspection; integrity is not a signature, scan or release approval."""

import base64
import csv
import hashlib
import io
import stat
import zipfile
from email.parser import BytesParser
from pathlib import Path

from .extraction import MAX_FILE_BYTES, MAX_TOTAL_BYTES, configuration, prepare, relative_path
from .files import EvidenceError
from .source_scan import PRIVATE_IMPORTS, PRIVATE_PACKAGES, dependency_name, normalized, scan_source


def inspect_wheel(root, profile, artifact):
    report, sources = prepare(root, profile)
    _, components, _ = configuration(root)
    artifact = Path(artifact)
    if artifact.is_symlink() or not artifact.is_file() or artifact.stat().st_nlink != 1:
        raise EvidenceError("invalid_distribution_file")
    with artifact.open("rb") as stream:
        raw = stream.read(MAX_TOTAL_BYTES + 1)
    if len(raw) > MAX_TOTAL_BYTES:
        raise EvidenceError("distribution_size_limit")
    files, total = {}, 0
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            if not 1 <= len(entries) <= 2000:
                raise EvidenceError("distribution_entry_limit")
            names = set()
            for entry in entries:
                name = relative_path(entry.filename)
                if name.casefold() in names or entry.is_dir() or entry.flag_bits & 1:
                    raise EvidenceError("invalid_distribution_entry")
                names.add(name.casefold())
                mode = entry.external_attr >> 16
                if stat.S_IFMT(mode) not in {0, stat.S_IFREG}:
                    raise EvidenceError("distribution_link_or_special_file")
                if (
                    entry.file_size > MAX_FILE_BYTES
                    or total + entry.file_size > MAX_TOTAL_BYTES
                    or any(part in {"tests", "synthetic_backend"} for part in name.split("/"))
                    or "synthetic_backend" in name
                    or any(
                        name.startswith(prefix + "/") or name == prefix + ".py"
                        for prefix in PRIVATE_IMPORTS
                    )
                ):
                    raise EvidenceError("distribution_content_denied")
                total += entry.file_size
                content = archive.read(entry)
                scan_source(name, content)
                files[name] = content
    except zipfile.BadZipFile, NotImplementedError, RuntimeError:
        raise EvidenceError("invalid_wheel_archive") from None
    metadata_paths = [name for name in files if name.endswith(".dist-info/METADATA")]
    if len(metadata_paths) != 1:
        raise EvidenceError("distribution_metadata_missing")
    prefix = metadata_paths[0].rsplit("/", 1)[0]
    metadata = BytesParser().parsebytes(files[metadata_paths[0]])
    if any(
        len(metadata.get_all(field, [])) != 1 for field in ("Name", "Version", "Metadata-Version")
    ):
        raise EvidenceError("ambiguous_wheel_identity")
    name = normalized(metadata.get("Name", ""))
    matches = [item for item in report["distributions"] if normalized(item["name"]) == name]
    if len(matches) != 1 or name not in components or components[name]["kind"] != "python":
        raise EvidenceError("unexpected_distribution")
    expected = matches[0]
    if prefix != name.replace("-", "_") + "-" + expected["version"] + ".dist-info":
        raise EvidenceError("distribution_metadata_path_drift")
    license_value = metadata.get("License-Expression", metadata.get("License"))
    if metadata.get("Version") != expected["version"] or license_value != expected["license"]:
        raise EvidenceError("distribution_identity_or_license_drift")
    for dependency in metadata.get_all("Requires-Dist", []):
        target = dependency_name(dependency)
        if target in PRIVATE_PACKAGES or (
            target in components and target not in report["components"]
        ):
            raise EvidenceError("distribution_private_or_missing_dependency")
    base = components[name]["path"]
    for notice in ["LICENSE", "NOTICE"] if expected["license"] == "Apache-2.0" else ["LICENSE"]:
        candidates = [
            content
            for path, content in files.items()
            if path.startswith(prefix + "/") and path.rsplit("/", 1)[-1] == notice
        ]
        if candidates != [sources[base + "/" + notice][0]]:
            raise EvidenceError("distribution_notice_missing_or_changed")
    record_path = prefix + "/RECORD"
    if record_path not in files or prefix + "/WHEEL" not in files:
        raise EvidenceError("wheel_record_or_metadata_missing")
    records = {}
    for row in csv.reader(io.StringIO(files[record_path].decode())):
        if len(row) != 3 or row[0] in records:
            raise EvidenceError("invalid_wheel_record")
        records[row[0]] = row[1:]
    if set(records) != set(files) or records[record_path] != ["", ""]:
        raise EvidenceError("incomplete_wheel_record")
    for path, content in files.items():
        if path == record_path:
            continue
        hashed = base64.urlsafe_b64encode(hashlib.sha256(content).digest()).rstrip(b"=").decode()
        if records[path] != ["sha256=" + hashed, str(len(content))]:
            raise EvidenceError("wheel_record_integrity_failed")
    return {
        "schema_version": "1.0.0",
        "distribution": expected["name"],
        "version": expected["version"],
        "artifact_sha256": hashlib.sha256(raw).hexdigest(),
        "record_integrity_verified": True,
        "source_notices_preserved": True,
        "signature_verified": False,
        "dependency_scan_executed": False,
        "secret_phi_absence_verified": False,
        "publication_authorized": False,
    }
