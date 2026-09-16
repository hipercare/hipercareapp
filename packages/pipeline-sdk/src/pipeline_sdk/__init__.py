"""No Django, chart entities, network, credentials, models or arbitrary plugin loading."""

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Literal

SCHEMA_VERSION = "1.0.0"


def digest(value: object) -> str:
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode()
    ).hexdigest()


@dataclass(frozen=True)
class SafetyProfile:
    key: str = "synthetic-no-model"
    version: str = "1.0.0"
    capabilities: tuple[str, ...] = ("synthetic-input", "structured-draft")
    max_attempts: int = 4
    model_execution: bool = False
    chart_mutation: bool = False
    retained_chart_content: bool = False
    requires_review: bool = True


@dataclass(frozen=True)
class Definition:
    key: str = "synthetic-review"
    version: str = "1.0.0"
    plugin: str = "synthetic-checklist"
    plugin_version: str = "1.0.0"
    input_contract: str = "synthetic-reference/1.0.0"
    output_contract: str = "synthetic-draft/1.0.0"
    steps: tuple[str, ...] = ("validate-input", "compose-draft")
    safety: SafetyProfile = SafetyProfile()

    def manifest(self) -> dict:
        # Canonical JSON, including arrays, is also the immutable database manifest.
        return json.loads(json.dumps(asdict(self)))

    @property
    def content_hash(self) -> str:
        return digest(self.manifest())


SYNTHETIC_DEFINITION = Definition()
SYNTHETIC_INPUT = {"schema_version": SCHEMA_VERSION, "fixture": "invented-checklist-v1"}


def resolve_definition(key: str, version: str, content_hash: str) -> Definition:
    definition = SYNTHETIC_DEFINITION
    if (key, version, content_hash) != (
        definition.key,
        definition.version,
        definition.content_hash,
    ):
        raise ValueError("pipeline_definition_not_allowed")
    return definition


def synthetic_draft(input_hash: str) -> dict:
    if input_hash != digest(SYNTHETIC_INPUT):
        raise ValueError("synthetic_input_mismatch")
    return {
        "schema_version": SCHEMA_VERSION,
        "status": "needs_review",
        "classification": "synthetic-only",
        "statement": "demo_unchecked",
        "input_hash": input_hash,
        "pipeline_version": "synthetic-review/1.0.0",
        "plugin_version": "synthetic-checklist/1.0.0",
        "policy_version": "synthetic-no-model/1.0.0",
        "validator_version": "synthetic-draft/1.0.0",
        "model_version": None,
        "prompt_version": None,
        "evidence_references": ["urn:hipercare:synthetic-fixture:invented-checklist-v1"],
    }


def validate_draft(value: dict) -> None:
    expected = synthetic_draft(digest(SYNTHETIC_INPUT))
    if value != expected:
        raise ValueError("invalid_synthetic_draft")


def review_statement(action: Literal["accept", "edit", "reject"], statement: str) -> str:
    expected = {"accept": "demo_unchecked", "edit": "demo_checked", "reject": "demo_rejected"}
    if action not in expected or statement != expected[action]:
        raise ValueError("invalid_review_statement")
    return statement
