import hashlib
import json
from pathlib import Path


class EvidenceError(ValueError):
    pass


def safe_file(root, relative):
    root = Path(root).resolve(strict=True)
    path = Path(relative)
    if path.is_absolute() or not path.parts or any(part in {".", ".."} for part in path.parts):
        raise EvidenceError("invalid_evidence_path")
    target = root
    for part in path.parts:
        target = target / part
        if target.is_symlink():
            raise EvidenceError("symlink_evidence_denied")
    if not target.resolve(strict=True).is_relative_to(root) or not target.is_file():
        raise EvidenceError("invalid_evidence_file")
    return target


def file_hash(path, max_bytes=64 * 1024 * 1024):
    hasher, total = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while chunk := stream.read(65536):
            total += len(chunk)
            if total > max_bytes:
                raise EvidenceError("evidence_size_limit")
            hasher.update(chunk)
    return hasher.hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError("duplicate_evidence_property")
        result[key] = value
    return result


def reject_constant(value):
    raise EvidenceError("invalid_evidence_number")


def read_json(path):
    with path.open("rb") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise EvidenceError("evidence_size_limit")
    try:
        return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
    except ValueError, UnicodeError:
        raise EvidenceError("invalid_evidence_json") from None
