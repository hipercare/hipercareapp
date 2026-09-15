"""Content-free EHRFire resource-change contract; not authorization to read a chart."""

from __future__ import annotations

import re
from datetime import datetime
from uuid import UUID

SCHEMA_VERSION = "1.0.0"
EVENT_TYPES = ("EhrResourceCreated", "EhrResourceUpdated", "EhrResourceDeleted")
UUID_FIELDS = ("event_id", "tenant_id", "resource_id", "version_id", "correlation_id")


def event_schema() -> dict:
    properties = {
        **{name: {"type": "string", "format": "uuid"} for name in UUID_FIELDS},
        "schema_version": {"const": SCHEMA_VERSION},
        "event_type": {"enum": list(EVENT_TYPES)},
        "resource_type": {"enum": ["Patient", "Observation", "Encounter"]},
        "version": {"type": "integer", "minimum": 1},
        "occurred_at": {"type": "string", "format": "date-time"},
        "classification": {"const": "restricted-identifiers"},
    }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:ehrfire:event:resource-change:1.0.0",
        "title": "EHRFire resource change v1 (no clinical or Consent events enabled)",
        "type": "object",
        "additionalProperties": False,
        "allOf": [
            {
                "if": {"properties": {"event_type": {"const": "EhrResourceCreated"}}},
                "then": {"properties": {"version": {"const": 1}}},
                "else": {"properties": {"version": {"minimum": 2}}},
            }
        ],
        "required": sorted(properties),
        "properties": properties,
    }


def validate_event(value: dict) -> None:
    try:
        if type(value) is not dict or set(value) != set(event_schema()["required"]):
            raise ValueError
        for name in UUID_FIELDS:
            if type(value[name]) is not str or str(UUID(value[name])) != value[name]:
                raise ValueError
        if (
            value["schema_version"] != SCHEMA_VERSION
            or value["classification"] != "restricted-identifiers"
            or value["event_type"] not in EVENT_TYPES
            or value["resource_type"] not in {"Patient", "Observation", "Encounter"}
            or type(value["version"]) is not int
            or value["version"] < 1
            or (value["event_type"] == EVENT_TYPES[0]) != (value["version"] == 1)
            or type(value["occurred_at"]) is not str
            or re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",
                value["occurred_at"],
            )
            is None
            or datetime.fromisoformat(value["occurred_at"]).utcoffset() is None
        ):
            raise ValueError
    except KeyError, TypeError, ValueError, AttributeError:
        raise ValueError("Invalid EHRFire resource-change envelope") from None
