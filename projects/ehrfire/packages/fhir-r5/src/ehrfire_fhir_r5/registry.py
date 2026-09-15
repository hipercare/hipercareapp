"""Pinned resource-model registry and lossless JSON validation."""

from __future__ import annotations

import copy
import hashlib
import json
from collections.abc import Mapping
from typing import Any

from fhir.resources.encounter import Encounter
from fhir.resources.observation import Observation
from fhir.resources.patient import Patient
from pydantic import BaseModel, ValidationError

FHIR_VERSION = "5.0.0"
FHIR_CORE_PACKAGE = "hl7.fhir.r5.core#5.0.0"

RESOURCE_MODELS: dict[str, type[BaseModel]] = {
    "Encounter": Encounter,
    "Observation": Observation,
    "Patient": Patient,
}


class InvalidFHIRResource(ValueError):
    """Raised when a resource is invalid for the supported R5 boundary."""


def canonical_json(resource: Mapping[str, Any]) -> str:
    """Return stable JSON used for hashing, never for display or logging."""
    try:
        return json.dumps(resource, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    except (TypeError, ValueError) as exc:
        raise InvalidFHIRResource("FHIR resources must contain only JSON values") from exc


def content_hash(resource: Mapping[str, Any]) -> str:
    """Hash a resource without exposing its clinical content."""
    return hashlib.sha256(canonical_json(resource).encode()).hexdigest()


def validate_resource(
    resource: Mapping[str, Any],
    *,
    expected_type: str | None = None,
    expected_id: str | None = None,
) -> dict[str, Any]:
    """Validate a supported R5 resource and retain its input JSON shape."""
    copied = copy.deepcopy(dict(resource))
    resource_type = copied.get("resourceType")
    if not isinstance(resource_type, str):
        raise InvalidFHIRResource("resourceType is required")
    if expected_type is not None and resource_type != expected_type:
        raise InvalidFHIRResource("resourceType does not match the request path")
    model = RESOURCE_MODELS.get(resource_type)
    if model is None:
        raise InvalidFHIRResource(f"Unsupported FHIR R5 resource type: {resource_type}")
    resource_id = copied.get("id")
    if expected_id is not None and resource_id != expected_id:
        raise InvalidFHIRResource("Resource id does not match the request path")
    try:
        model.model_validate(copied)
        canonical_json(copied)
    except ValidationError as exc:
        raise InvalidFHIRResource("Resource failed FHIR R5 model validation") from exc
    return copied


def profile_canonicals(resource: Mapping[str, Any]) -> tuple[str, ...]:
    """Return sorted, distinct profile canonicals from `meta.profile`."""
    meta = resource.get("meta")
    profiles = meta.get("profile", []) if isinstance(meta, Mapping) else []
    if not isinstance(profiles, list):
        return ()
    return tuple(sorted({value for value in profiles if isinstance(value, str) and value}))
