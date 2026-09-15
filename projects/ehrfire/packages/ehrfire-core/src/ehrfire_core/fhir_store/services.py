from __future__ import annotations

import copy
import hashlib
import re
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from django.db import IntegrityError, models, transaction
from django.db.models import F
from django.utils import timezone
from ehrfire_fhir_r5 import (
    canonical_json,
    content_hash,
    extract_search_values,
    validate_resource,
)
from ehrfire_fhir_r5.registry import InvalidFHIRResource, profile_canonicals

from ehrfire_core.authorization import Action, QueryConstraint
from ehrfire_core.authorization.repository import protected
from ehrfire_core.fhir_store.models import (
    DELETION_CONTENT_HASH,
    FhirAuditEvent,
    FhirIdempotencyRecord,
    FhirOutboxEvent,
    FhirResource,
    FhirResourceVersion,
    FhirSearchDate,
    FhirSearchReference,
    FhirSearchString,
    FhirSearchToken,
)
from ehrfire_core.tenancy.models import Tenant

SUPPORTED_SEARCH_PARAMETERS: dict[str, frozenset[str]] = {
    "Encounter": frozenset({"date", "subject"}),
    "Observation": frozenset({"code", "date", "subject"}),
    "Patient": frozenset({"identifier", "name"}),
}
LOCAL_REFERENCE_PATTERN = re.compile(
    r"^(?P<resource_type>Encounter|Observation|Patient)/"
    r"(?P<logical_id>[A-Za-z0-9\-.]{1,64})"
    r"(?:/_history/(?P<version>[1-9][0-9]*))?$"
)
FHIR_ID_PATTERN = re.compile(r"^[A-Za-z0-9\-.]{1,64}$")
IDEMPOTENCY_KEY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:~\-]{7,127}$")


class ResourceNotFound(LookupError):
    pass


class ResourceConflict(RuntimeError):
    pass


class UnsupportedSearch(ValueError):
    pass


@dataclass(frozen=True)
class CreateResourceResult:
    version: FhirResourceVersion
    replayed: bool


def _actor_reference(actor: object | None) -> str:
    if actor is None:
        return ""
    actor_id = getattr(actor, "pk", None)
    return f"User/{actor_id}" if actor_id is not None else ""


def _prepare_payload(
    payload: Mapping[str, Any], *, resource_type: str, logical_id: str | None
) -> tuple[str, dict[str, Any]]:
    prepared = copy.deepcopy(dict(payload))
    prepared_id = logical_id or prepared.get("id") or str(uuid.uuid4())
    if not isinstance(prepared_id, str) or FHIR_ID_PATTERN.fullmatch(prepared_id) is None:
        raise InvalidFHIRResource("FHIR resource id is invalid")
    prepared["id"] = prepared_id
    return prepared_id, validate_resource(
        prepared,
        expected_type=resource_type,
        expected_id=prepared_id,
    )


def _index_version(version: FhirResourceVersion) -> None:
    for value in extract_search_values(version.payload):
        if value.kind == "token":
            FhirSearchToken.objects.create(
                version=version,
                parameter=value.parameter,
                system=value.system,
                code=value.value,
            )
        elif value.kind == "string":
            FhirSearchString.objects.create(
                version=version,
                parameter=value.parameter,
                value=value.value,
            )
        elif value.kind == "reference":
            FhirSearchReference.objects.create(
                version=version,
                parameter=value.parameter,
                reference=value.value,
            )
        elif value.kind == "date":
            FhirSearchDate.objects.create(
                version=version,
                parameter=value.parameter,
                start_value=value.value,
                end_value=value.end_value,
            )


def _reference_values(value: object) -> list[str]:
    references: list[str] = []
    if isinstance(value, Mapping):
        reference = value.get("reference")
        if isinstance(reference, str) and reference:
            references.append(reference)
        for nested in value.values():
            references.extend(_reference_values(nested))
    elif isinstance(value, list):
        for nested in value:
            references.extend(_reference_values(nested))
    return references


def _contained_ids(payload: Mapping[str, Any]) -> set[str]:
    contained = payload.get("contained", [])
    if not isinstance(contained, list):
        return set()
    identifiers: set[str] = set()
    for resource in contained:
        if not isinstance(resource, Mapping):
            continue
        logical_id = resource.get("id")
        if not isinstance(logical_id, str) or FHIR_ID_PATTERN.fullmatch(logical_id) is None:
            raise InvalidFHIRResource("Contained resources require a valid id")
        if logical_id in identifiers:
            raise InvalidFHIRResource("Contained resource ids must be unique")
        identifiers.add(logical_id)
    return identifiers


def _validate_local_references(
    tenant: Tenant,
    payload: Mapping[str, Any],
    *,
    self_reference: tuple[str, str] | None = None,
) -> None:
    contained_ids = _contained_ids(payload)
    for value in _reference_values(payload):
        if value.startswith("#"):
            if value[1:] not in contained_ids:
                raise InvalidFHIRResource("Contained reference is unavailable")
            continue
        matched = LOCAL_REFERENCE_PATTERN.fullmatch(value)
        if matched is None:
            raise InvalidFHIRResource(
                "External or unsupported references are not enabled for this repository"
            )
        target = (matched.group("resource_type"), matched.group("logical_id"))
        requested_version = matched.group("version")
        if target == self_reference and requested_version is None:
            continue
        reference = FhirResource.objects.filter(
            tenant=tenant,
            resource_type=target[0],
            logical_id=target[1],
            deleted_at__isnull=True,
        ).first()
        if reference is None:
            raise InvalidFHIRResource("Referenced resource is unavailable")
        if (
            requested_version is not None
            and not reference.versions.filter(
                version=int(requested_version),
                is_deleted=False,
            ).exists()
        ):
            raise InvalidFHIRResource("Referenced resource version is unavailable")


def _record_outbox_event(
    resource: FhirResource,
    version: FhirResourceVersion,
    event_type: str,
) -> FhirOutboxEvent:
    """Write a payload-free event in the resource mutation transaction."""
    return FhirOutboxEvent.objects.create(
        tenant=resource.tenant,
        resource=resource,
        version=version,
        event_type=event_type,
    )


def _append_version(
    resource: FhirResource,
    payload: Mapping[str, Any],
    *,
    actor: object | None,
    request_id: uuid.UUID | None,
    provenance_reference: str,
) -> FhirResourceVersion:
    next_version = resource.current_version + 1
    effective_request_id = request_id or uuid.uuid4()
    version = FhirResourceVersion.objects.create(
        resource=resource,
        version=next_version,
        payload=dict(payload),
        profiles=list(profile_canonicals(payload)),
        content_hash=content_hash(payload),
        actor_reference=_actor_reference(actor),
        request_id=effective_request_id,
        provenance_reference=provenance_reference,
    )
    _index_version(version)
    resource.current_version = next_version
    resource.save(update_fields=["current_version", "updated_at"])
    record_audit_event(
        tenant=resource.tenant,
        action=(
            FhirAuditEvent.Action.CREATE if next_version == 1 else FhirAuditEvent.Action.UPDATE
        ),
        resource_type=resource.resource_type,
        version=version,
        actor=actor,
        request_id=effective_request_id,
    )
    _record_outbox_event(
        resource,
        version,
        (
            FhirOutboxEvent.EventType.CREATE
            if next_version == 1
            else FhirOutboxEvent.EventType.UPDATE
        ),
    )
    return version


def record_audit_event(
    *,
    tenant: Tenant,
    action: str,
    resource_type: str,
    version: FhirResourceVersion | None = None,
    actor: object | None = None,
    request_id: uuid.UUID | None = None,
) -> FhirAuditEvent:
    """Append an audit event without copying clinical payload content."""
    return FhirAuditEvent.objects.create(
        tenant=tenant,
        action=action,
        resource_type=resource_type,
        logical_id=version.resource.logical_id if version is not None else "",
        version=version,
        actor_reference=_actor_reference(actor),
        request_id=request_id or uuid.uuid4(),
    )


@protected(Action.CREATE)
def create_resource(
    *,
    tenant: Tenant,
    resource_type: str,
    payload: Mapping[str, Any],
    idempotency_key: str,
    actor: object | None = None,
    request_id: uuid.UUID | None = None,
    provenance_reference: str = "",
) -> CreateResourceResult:
    """Idempotently create the first immutable version of a supported resource."""
    if IDEMPOTENCY_KEY_PATTERN.fullmatch(idempotency_key) is None:
        raise InvalidFHIRResource("Idempotency-Key must be 8-128 safe ASCII characters")
    key_hash = hashlib.sha256(idempotency_key.encode()).hexdigest()
    request_hash = hashlib.sha256(
        canonical_json(
            {
                "operation": FhirIdempotencyRecord.Operation.CREATE,
                "resourceType": resource_type,
                "payload": dict(payload),
            }
        ).encode()
    ).hexdigest()
    with transaction.atomic():
        locked_tenant = Tenant.objects.select_for_update().get(pk=tenant.pk)
        existing = (
            FhirIdempotencyRecord.objects.select_related("version__resource")
            .filter(tenant=locked_tenant, key_hash=key_hash)
            .first()
        )
        if existing is not None:
            if (
                existing.operation != FhirIdempotencyRecord.Operation.CREATE
                or existing.resource_type != resource_type
                or existing.request_hash != request_hash
            ):
                raise ResourceConflict("Idempotency-Key was already used for another request")
            record_audit_event(
                tenant=locked_tenant,
                action=FhirAuditEvent.Action.CREATE,
                resource_type=resource_type,
                version=existing.version,
                actor=actor,
                request_id=request_id,
            )
            return CreateResourceResult(version=existing.version, replayed=True)

        logical_id, prepared = _prepare_payload(
            payload, resource_type=resource_type, logical_id=None
        )
        _validate_local_references(
            locked_tenant,
            prepared,
            self_reference=(resource_type, logical_id),
        )
        try:
            resource = FhirResource.objects.create(
                tenant=locked_tenant,
                resource_type=resource_type,
                logical_id=logical_id,
            )
        except IntegrityError as exc:
            raise ResourceConflict("A resource with this logical id already exists") from exc
        version = _append_version(
            resource,
            prepared,
            actor=actor,
            request_id=request_id,
            provenance_reference=provenance_reference,
        )
        FhirIdempotencyRecord.objects.create(
            tenant=locked_tenant,
            key_hash=key_hash,
            request_hash=request_hash,
            operation=FhirIdempotencyRecord.Operation.CREATE,
            resource_type=resource_type,
            version=version,
        )
        return CreateResourceResult(version=version, replayed=False)


@protected(Action.UPDATE)
def update_resource(
    *,
    tenant: Tenant,
    resource_type: str,
    logical_id: str,
    payload: Mapping[str, Any],
    expected_version: int,
    actor: object | None = None,
    request_id: uuid.UUID | None = None,
    provenance_reference: str = "",
) -> FhirResourceVersion:
    """Append a resource version under an optimistic-concurrency lock."""
    _, prepared = _prepare_payload(payload, resource_type=resource_type, logical_id=logical_id)
    with transaction.atomic():
        try:
            resource = FhirResource.objects.select_for_update().get(
                tenant=tenant,
                resource_type=resource_type,
                logical_id=logical_id,
                deleted_at__isnull=True,
            )
        except FhirResource.DoesNotExist as exc:
            raise ResourceNotFound("FHIR resource was not found") from exc
        if resource.current_version != expected_version:
            raise ResourceConflict("FHIR resource version does not match If-Match")
        _validate_local_references(
            tenant,
            prepared,
            self_reference=(resource_type, logical_id),
        )
        return _append_version(
            resource,
            prepared,
            actor=actor,
            request_id=request_id,
            provenance_reference=provenance_reference,
        )


@protected(Action.DELETE)
def delete_resource(
    *,
    tenant: Tenant,
    resource_type: str,
    logical_id: str,
    expected_version: int,
    actor: object | None = None,
    request_id: uuid.UUID | None = None,
) -> FhirResourceVersion:
    """Append a deletion tombstone under an optimistic-concurrency lock."""
    with transaction.atomic():
        try:
            resource = FhirResource.objects.select_for_update().get(
                tenant=tenant,
                resource_type=resource_type,
                logical_id=logical_id,
            )
        except FhirResource.DoesNotExist as exc:
            raise ResourceNotFound("FHIR resource was not found") from exc
        if resource.current_version != expected_version:
            raise ResourceConflict("FHIR resource version does not match If-Match")
        if resource.deleted_at is not None:
            version = resource.versions.get(version=resource.current_version)
            record_audit_event(
                tenant=tenant,
                action=FhirAuditEvent.Action.DELETE,
                resource_type=resource_type,
                version=version,
                actor=actor,
                request_id=request_id,
            )
            return version

        effective_request_id = request_id or uuid.uuid4()
        next_version = resource.current_version + 1
        version = FhirResourceVersion.objects.create(
            resource=resource,
            version=next_version,
            payload=None,
            is_deleted=True,
            profiles=[],
            content_hash=DELETION_CONTENT_HASH,
            actor_reference=_actor_reference(actor),
            request_id=effective_request_id,
        )
        resource.current_version = next_version
        resource.deleted_at = timezone.now()
        resource.save(update_fields=["current_version", "deleted_at", "updated_at"])
        record_audit_event(
            tenant=tenant,
            action=FhirAuditEvent.Action.DELETE,
            resource_type=resource_type,
            version=version,
            actor=actor,
            request_id=effective_request_id,
        )
        _record_outbox_event(resource, version, FhirOutboxEvent.EventType.DELETE)
        return version


@protected(Action.READ)
def read_resource(*, tenant: Tenant, resource_type: str, logical_id: str) -> FhirResourceVersion:
    try:
        resource = FhirResource.objects.get(
            tenant=tenant,
            resource_type=resource_type,
            logical_id=logical_id,
        )
        return resource.versions.get(version=resource.current_version)
    except (FhirResource.DoesNotExist, FhirResourceVersion.DoesNotExist) as exc:
        raise ResourceNotFound("FHIR resource was not found") from exc


@protected(Action.VREAD)
def read_resource_version(
    *, tenant: Tenant, resource_type: str, logical_id: str, version: int
) -> FhirResourceVersion:
    try:
        return FhirResourceVersion.objects.select_related("resource").get(
            resource__tenant=tenant,
            resource__resource_type=resource_type,
            resource__logical_id=logical_id,
            version=version,
        )
    except FhirResourceVersion.DoesNotExist as exc:
        raise ResourceNotFound("FHIR resource version was not found") from exc


@protected(Action.HISTORY)
def resource_history(
    *, tenant: Tenant, resource_type: str, logical_id: str
) -> list[FhirResourceVersion]:
    resource = FhirResource.objects.filter(
        tenant=tenant,
        resource_type=resource_type,
        logical_id=logical_id,
    ).first()
    if resource is None:
        raise ResourceNotFound("FHIR resource was not found")
    return list(resource.versions.select_related("resource").order_by("-version"))


def _current_index_query(model: type[models.Model], tenant: Tenant, resource_type: str):
    return model.objects.filter(
        version__resource__tenant=tenant,
        version__resource__resource_type=resource_type,
        version__resource__deleted_at__isnull=True,
        version__version=F("version__resource__current_version"),
    )


@protected(Action.SEARCH)
def search_resources(
    *,
    tenant: Tenant,
    resource_type: str,
    parameters: Mapping[str, str],
    limit: int = 50,
    _constraint: QueryConstraint,
) -> list[FhirResourceVersion]:
    """Search current versions using only the first explicitly supported indexes."""
    if limit < 1 or limit > 100:
        raise UnsupportedSearch("Search count must be between 1 and 100")
    supported = SUPPORTED_SEARCH_PARAMETERS.get(resource_type)
    if supported is None:
        raise UnsupportedSearch("Resource type does not support search")
    unknown = set(parameters) - supported
    if unknown:
        raise UnsupportedSearch(f"Unsupported search parameter: {sorted(unknown)[0]}")

    resources = FhirResource.objects.filter(
        tenant=tenant,
        resource_type=resource_type,
        deleted_at__isnull=True,
    )
    if _constraint.logical_ids is not None:
        resources = resources.filter(logical_id__in=_constraint.logical_ids)
    for parameter, value in sorted(parameters.items()):
        if not value:
            raise UnsupportedSearch("Search values cannot be empty")
        if parameter in {"identifier", "code"}:
            system, separator, code = value.partition("|")
            if not separator:
                code = system
                system = ""
            if not code:
                raise UnsupportedSearch("Token search requires a code")
            matches = _current_index_query(FhirSearchToken, tenant, resource_type).filter(
                parameter=parameter,
                code=code,
            )
            if system:
                matches = matches.filter(system=system)
        elif parameter == "name":
            from ehrfire_fhir_r5.search import normalize_string

            matches = _current_index_query(FhirSearchString, tenant, resource_type).filter(
                parameter=parameter,
                value__startswith=normalize_string(value),
            )
        elif parameter == "subject":
            matches = _current_index_query(FhirSearchReference, tenant, resource_type).filter(
                parameter=parameter,
                reference=value,
            )
        elif parameter == "date":
            matches = _current_index_query(FhirSearchDate, tenant, resource_type).filter(
                parameter=parameter,
                start_value=value,
            )
        else:  # pragma: no cover - guarded by the support table
            raise UnsupportedSearch(f"Unsupported search parameter: {parameter}")
        resources = resources.filter(id__in=matches.values("version__resource_id"))

    return list(
        FhirResourceVersion.objects.filter(
            resource__in=resources,
            version=F("resource__current_version"),
        )
        .select_related("resource")
        .order_by("resource__logical_id")[:limit]
    )
