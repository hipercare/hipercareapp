from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol

from django.conf import settings

from .contracts import RepositoryResourceNotFound, RepositoryTransportUnavailable


class FHIRTransport(Protocol):
    """Minimum read boundary required by the first Connected adapter."""

    def read(self, resource_type: str, resource_id: str) -> Mapping[str, object]: ...


class DisabledFHIRTransport:
    """Fail-closed placeholder until an approved authenticated client is implemented."""

    def read(self, resource_type: str, resource_id: str) -> Mapping[str, object]:
        raise RepositoryTransportUnavailable("External FHIR transport is unavailable")


class SyntheticFHIRTransport:
    """Deterministic, network-free FHIR transport restricted to test/CI settings."""

    def __init__(self, resources: Mapping[tuple[str, str], Mapping[str, object]]) -> None:
        if not settings.HIPERCARE_ALLOW_SYNTHETIC_FHIR:
            raise RepositoryTransportUnavailable("Synthetic FHIR transport is disabled")
        self._resources = dict(resources)

    def read(self, resource_type: str, resource_id: str) -> Mapping[str, object]:
        resource = self._resources.get((resource_type, resource_id))
        if resource is None:
            raise RepositoryResourceNotFound("Clinical context was not found")
        return resource
