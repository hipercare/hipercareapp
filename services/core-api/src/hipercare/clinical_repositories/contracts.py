from __future__ import annotations

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class RepositoryOperation(StrEnum):
    RESOLVE_CONTEXT = "resolve-context"
    READ_SNAPSHOT_MANIFEST = "read-snapshot-manifest"
    WRITE_SIGNED_DOCUMENT = "write-signed-document"


@dataclass(frozen=True, slots=True)
class ClinicalContextRequest:
    organization_id: UUID
    patient_id: UUID
    purpose_of_use: str
    encounter_id: UUID | None = None

    def __post_init__(self) -> None:
        if not re.fullmatch(r"[a-z][a-z0-9-]{2,79}", self.purpose_of_use):
            raise ValueError("purpose_of_use must be a stable policy key")


@dataclass(frozen=True, slots=True)
class ResolvedClinicalContext:
    repository_key: str
    organization_id: UUID
    patient_id: UUID
    encounter_id: UUID | None
    purpose_of_use: str
    source_version: str
    resource_references: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ClinicalSnapshotManifest:
    schema_version: str
    repository_key: str
    patient_id: UUID
    purpose_of_use: str
    source_version: str
    resource_references: tuple[str, ...]


class RepositoryError(RuntimeError):
    """Base error that can be mapped without leaking repository detail."""


class RepositoryNotConfigured(RepositoryError):
    pass


class RepositoryResourceNotFound(RepositoryError):
    pass


class RepositoryReconciliationRequired(RepositoryError):
    pass


class RepositoryVersionConflict(RepositoryError):
    pass


class RepositoryTransportUnavailable(RepositoryError):
    pass


class UnsupportedRepository(RepositoryError):
    pass


class ClinicalRepository(ABC):
    key: str

    @property
    @abstractmethod
    def operations(self) -> frozenset[RepositoryOperation]: ...

    @abstractmethod
    def resolve_context(self, request: ClinicalContextRequest) -> ResolvedClinicalContext: ...

    @abstractmethod
    def build_snapshot_manifest(
        self, context: ResolvedClinicalContext
    ) -> ClinicalSnapshotManifest: ...
