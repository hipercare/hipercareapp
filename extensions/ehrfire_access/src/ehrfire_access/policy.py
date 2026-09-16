"""Exact synthetic policy contract. No clinical or jurisdiction rules are shipped."""

import hashlib
import json
from dataclasses import asdict, dataclass

READ_ACTIONS = ("read", "vread", "history", "search")


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode()
    ).hexdigest()


@dataclass(frozen=True)
class PolicyPack:
    key: str
    version: str
    purpose: str = "synthetic-demo"
    actions: tuple[str, ...] = READ_ACTIONS
    resource_types: tuple[str, ...] = ("Patient", "Encounter", "Observation")
    max_grant_seconds: int = 86400
    clinical_approved: bool = False

    def validate(self):
        if (
            not self.key
            or not self.version
            or self.purpose != "synthetic-demo"
            or self.clinical_approved is not False
            or not self.actions
            or not set(self.actions) <= set(READ_ACTIONS)
            or not self.resource_types
            or not set(self.resource_types) <= {"Patient", "Encounter", "Observation"}
            or not 1 <= self.max_grant_seconds <= 86400
        ):
            raise ValueError("Unsupported access policy pack")

    @property
    def content_hash(self):
        self.validate()
        return digest(asdict(self))
