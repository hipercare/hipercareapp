from __future__ import annotations

import re
import uuid
from collections.abc import Mapping
from datetime import datetime
from email.utils import format_datetime
from typing import Any

from django.conf import settings
from django.http import Http404
from ehrfire_core.authorization import Action, AuthorizationRequest, Principal
from ehrfire_core.authorization.enforcement import AccessDenied
from ehrfire_core.fhir_store.services import (
    ResourceConflict,
    ResourceNotFound,
    UnsupportedSearch,
    create_resource,
    delete_resource,
    read_resource,
    read_resource_version,
    resource_history,
    search_resources,
    update_resource,
)
from ehrfire_core.tenancy.models import Tenant, TenantMembership
from ehrfire_fhir_r5 import FHIR_VERSION, InvalidFHIRResource
from ehrfire_fhir_r5.catalog import REST_TYPES
from rest_framework import exceptions, status
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny
from rest_framework.renderers import JSONRenderer
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

FHIR_MEDIA_TYPE = "application/fhir+json"
ETAG_PATTERN = re.compile(r'^(?:W/)?"(?P<version>[1-9][0-9]*)"$')


def operation_outcome(code: str, diagnostics: str) -> dict[str, object]:
    return {
        "resourceType": "OperationOutcome",
        "issue": [
            {
                "severity": "error",
                "code": code,
                "diagnostics": diagnostics,
            }
        ],
    }


def fhir_response(
    payload: Mapping[str, Any],
    *,
    response_status: int = status.HTTP_200_OK,
    headers: Mapping[str, str] | None = None,
) -> Response:
    return Response(
        dict(payload),
        status=response_status,
        headers=dict(headers or {}),
        content_type=FHIR_MEDIA_TYPE,
    )


class FHIRJSONParser(JSONParser):
    media_type = FHIR_MEDIA_TYPE


class FHIRJSONRenderer(JSONRenderer):
    media_type = FHIR_MEDIA_TYPE
    format = "json"


def tenant_for_request(request: Request, *, write: bool = False) -> Tenant:
    supplied = request.headers.get("X-EHRFIRE-Tenant-ID", "")
    try:
        tenant_id = uuid.UUID(supplied)
    except ValueError as exc:
        raise exceptions.PermissionDenied("Active tenant membership is required") from exc
    memberships = TenantMembership.objects.select_related("tenant").filter(
        tenant_id=tenant_id,
        tenant__is_active=True,
        user=request.user,
        is_active=True,
    )
    membership = memberships.first()
    if membership is None:
        raise exceptions.PermissionDenied("Active tenant membership is required")
    write_roles = {
        TenantMembership.Role.ADMINISTRATOR,
        TenantMembership.Role.CLINICIAN,
        TenantMembership.Role.NURSE,
    }
    if write and not memberships.filter(role__in=write_roles).exists():
        raise exceptions.PermissionDenied("Clinical write access is not permitted")
    return membership.tenant


def authorization_for_request(
    request: Request,
    action: Action,
    resource_type: str,
    logical_id: str | None = None,
    version: int | None = None,
) -> AuthorizationRequest:
    tenant = tenant_for_request(
        request, write=action in {Action.CREATE, Action.UPDATE, Action.DELETE}
    )
    return AuthorizationRequest(
        principal=Principal(subject=str(request.user.pk)),
        tenant_id=tenant.pk,
        action=action,
        resource_type=resource_type,
        logical_id=logical_id,
        version=version,
        correlation_id=request_id(request),
    )


def request_id(request: Request) -> uuid.UUID:
    supplied = request.headers.get("X-Request-ID", "")
    try:
        return uuid.UUID(supplied)
    except ValueError:
        return uuid.uuid4()


def parse_if_match(request: Request) -> int:
    supplied = request.headers.get("If-Match", "")
    matched = ETAG_PATTERN.fullmatch(supplied)
    if matched is None:
        raise exceptions.ParseError('If-Match must contain a resource ETag such as W/"1"')
    return int(matched.group("version"))


def version_headers(
    resource_type: str,
    logical_id: str,
    version: int,
    recorded_at: datetime,
) -> dict[str, str]:
    return {
        "ETag": f'W/"{version}"',
        "Last-Modified": format_datetime(recorded_at, usegmt=True),
        "Location": f"/fhir/R5/{resource_type}/{logical_id}/_history/{version}",
    }


class FhirAPIView(APIView):
    """Translate all expected failures to minimally revealing OperationOutcome values."""

    parser_classes = (FHIRJSONParser, JSONParser)
    renderer_classes = (FHIRJSONRenderer,)

    def initial(self, request, *args, **kwargs):
        kind = kwargs.get("resource_type")
        if kind is not None and kind not in REST_TYPES:
            raise Http404
        return super().initial(request, *args, **kwargs)

    def handle_exception(self, exc: Exception) -> Response:
        if isinstance(exc, exceptions.NotAuthenticated):
            return fhir_response(
                operation_outcome("login", "Authentication is required"),
                response_status=status.HTTP_401_UNAUTHORIZED,
            )
        if isinstance(exc, (exceptions.PermissionDenied, AccessDenied)):
            return fhir_response(
                operation_outcome("forbidden", "Access is not permitted"),
                response_status=status.HTTP_403_FORBIDDEN,
            )
        if isinstance(exc, exceptions.ParseError | InvalidFHIRResource):
            return fhir_response(
                operation_outcome("invalid", str(exc)),
                response_status=status.HTTP_400_BAD_REQUEST,
            )
        if isinstance(exc, exceptions.UnsupportedMediaType):
            return fhir_response(
                operation_outcome("invalid", "Content-Type must identify a supported JSON format"),
                response_status=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            )
        if isinstance(exc, exceptions.NotAcceptable):
            return fhir_response(
                operation_outcome("not-supported", "Requested response format is not supported"),
                response_status=status.HTTP_406_NOT_ACCEPTABLE,
            )
        if isinstance(exc, exceptions.MethodNotAllowed):
            return fhir_response(
                operation_outcome("not-supported", "FHIR interaction is not supported"),
                response_status=status.HTTP_405_METHOD_NOT_ALLOWED,
            )
        if isinstance(exc, exceptions.Throttled):
            return fhir_response(
                operation_outcome("throttled", "Request rate limit exceeded"),
                response_status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        if isinstance(exc, UnsupportedSearch):
            return fhir_response(
                operation_outcome("not-supported", str(exc)),
                response_status=status.HTTP_400_BAD_REQUEST,
            )
        if isinstance(exc, ResourceConflict):
            return fhir_response(
                operation_outcome("conflict", str(exc)),
                response_status=status.HTTP_409_CONFLICT,
            )
        if isinstance(exc, (ResourceNotFound, Http404)):
            return fhir_response(
                operation_outcome("not-found", "FHIR resource was not found"),
                response_status=status.HTTP_404_NOT_FOUND,
            )
        if isinstance(exc, exceptions.ValidationError):
            return fhir_response(
                operation_outcome("invalid", "Request validation failed"),
                response_status=status.HTTP_400_BAD_REQUEST,
            )
        return super().handle_exception(exc)


class CapabilityStatementView(FhirAPIView):
    permission_classes = (AllowAny,)

    def get(self, request: Request) -> Response:
        resources = []
        for resource_type, search_parameters in {
            "Encounter": (("date", "date"), ("subject", "reference")),
            "Observation": (
                ("code", "token"),
                ("date", "date"),
                ("subject", "reference"),
            ),
            "Patient": (("identifier", "token"), ("name", "string")),
        }.items():
            resources.append(
                {
                    "type": resource_type,
                    "interaction": [
                        {"code": "read"},
                        {"code": "vread"},
                        {"code": "update"},
                        {"code": "create"},
                        {"code": "delete"},
                        {"code": "search-type"},
                        {"code": "history-instance"},
                    ],
                    "versioning": "versioned-update",
                    "conditionalCreate": False,
                    "conditionalUpdate": False,
                    "searchParam": [
                        {"name": parameter, "type": parameter_type}
                        for parameter, parameter_type in search_parameters
                    ],
                }
            )
        return fhir_response(
            {
                "resourceType": "CapabilityStatement",
                "status": "draft",
                "experimental": True,
                "date": "2026-09-05",
                "kind": "instance",
                "fhirVersion": FHIR_VERSION,
                "software": {
                    "name": settings.EHRFIRE_BRAND_NAME,
                    "version": settings.EHRFIRE_RELEASE_VERSION,
                },
                "format": ["application/fhir+json"],
                "rest": [{"mode": "server", "resource": resources}],
            }
        )


class ResourceCollectionView(FhirAPIView):
    def get(self, request: Request, resource_type: str) -> Response:
        tenant = tenant_for_request(request)
        allowed_control = {"_count"}
        duplicated = [
            name for name in request.query_params if len(request.query_params.getlist(name)) > 1
        ]
        if duplicated:
            raise UnsupportedSearch("Repeated search parameters are not supported")
        parameter_values = {
            name: value
            for name, value in request.query_params.items()
            if name not in allowed_control
        }
        try:
            count = int(request.query_params.get("_count", "50"))
        except ValueError as exc:
            raise UnsupportedSearch("_count must be an integer") from exc
        versions = search_resources(
            authorization=authorization_for_request(request, Action.SEARCH, resource_type),
            tenant=tenant,
            resource_type=resource_type,
            parameters=parameter_values,
            limit=count,
        )
        return fhir_response(
            {
                "resourceType": "Bundle",
                "type": "searchset",
                "link": [{"relation": "self", "url": request.build_absolute_uri()}],
                "total": len(versions),
                "entry": [
                    {
                        "fullUrl": request.build_absolute_uri(
                            f"/fhir/R5/{resource_type}/{version.resource.logical_id}"
                        ),
                        "resource": version.payload,
                        "search": {"mode": "match"},
                    }
                    for version in versions
                ],
            }
        )

    def post(self, request: Request, resource_type: str) -> Response:
        if not isinstance(request.data, Mapping):
            raise exceptions.ParseError("FHIR request body must be a JSON object")
        tenant = tenant_for_request(request, write=True)
        result = create_resource(
            authorization=authorization_for_request(
                request, Action.CREATE, resource_type, request.data.get("id")
            ),
            tenant=tenant,
            resource_type=resource_type,
            payload=request.data,
            idempotency_key=request.headers.get("Idempotency-Key", ""),
            actor=request.user,
            request_id=request_id(request),
        )
        version = result.version
        return fhir_response(
            version.payload,
            response_status=status.HTTP_201_CREATED,
            headers={
                **version_headers(
                    resource_type,
                    version.resource.logical_id,
                    version.version,
                    version.recorded_at,
                ),
                "Idempotency-Replayed": str(result.replayed).lower(),
            },
        )


class ResourceDetailView(FhirAPIView):
    def get(self, request: Request, resource_type: str, logical_id: str) -> Response:
        tenant = tenant_for_request(request)
        version = read_resource(
            authorization=authorization_for_request(
                request, Action.READ, resource_type, logical_id
            ),
            tenant=tenant,
            resource_type=resource_type,
            logical_id=logical_id,
        )
        if version.is_deleted:
            return fhir_response(
                operation_outcome("deleted", "FHIR resource was deleted"),
                response_status=status.HTTP_410_GONE,
                headers=version_headers(
                    resource_type,
                    logical_id,
                    version.version,
                    version.recorded_at,
                ),
            )
        return fhir_response(
            version.payload,
            headers=version_headers(
                resource_type,
                logical_id,
                version.version,
                version.recorded_at,
            ),
        )

    def put(self, request: Request, resource_type: str, logical_id: str) -> Response:
        if not isinstance(request.data, Mapping):
            raise exceptions.ParseError("FHIR request body must be a JSON object")
        version = update_resource(
            authorization=authorization_for_request(
                request, Action.UPDATE, resource_type, logical_id
            ),
            tenant=tenant_for_request(request, write=True),
            resource_type=resource_type,
            logical_id=logical_id,
            payload=request.data,
            expected_version=parse_if_match(request),
            actor=request.user,
            request_id=request_id(request),
        )
        return fhir_response(
            version.payload,
            headers=version_headers(
                resource_type,
                logical_id,
                version.version,
                version.recorded_at,
            ),
        )

    def delete(self, request: Request, resource_type: str, logical_id: str) -> Response:
        version = delete_resource(
            authorization=authorization_for_request(
                request, Action.DELETE, resource_type, logical_id
            ),
            tenant=tenant_for_request(request, write=True),
            resource_type=resource_type,
            logical_id=logical_id,
            expected_version=parse_if_match(request),
            actor=request.user,
            request_id=request_id(request),
        )
        return Response(
            status=status.HTTP_204_NO_CONTENT,
            headers=version_headers(
                resource_type,
                logical_id,
                version.version,
                version.recorded_at,
            ),
        )


class ResourceHistoryView(FhirAPIView):
    def get(self, request: Request, resource_type: str, logical_id: str) -> Response:
        tenant = tenant_for_request(request)
        versions = resource_history(
            authorization=authorization_for_request(
                request, Action.HISTORY, resource_type, logical_id
            ),
            tenant=tenant,
            resource_type=resource_type,
            logical_id=logical_id,
        )
        return fhir_response(
            {
                "resourceType": "Bundle",
                "type": "history",
                "link": [{"relation": "self", "url": request.build_absolute_uri()}],
                "total": len(versions),
                "entry": [
                    {
                        "fullUrl": request.build_absolute_uri(
                            f"/fhir/R5/{resource_type}/{logical_id}"
                        ),
                        **({} if version.is_deleted else {"resource": version.payload}),
                        "request": {
                            "method": (
                                "DELETE"
                                if version.is_deleted
                                else "POST"
                                if version.version == 1
                                else "PUT"
                            ),
                            "url": (
                                resource_type
                                if version.version == 1
                                else f"{resource_type}/{logical_id}"
                            ),
                        },
                        "response": {
                            "status": (
                                "204"
                                if version.is_deleted
                                else "201"
                                if version.version == 1
                                else "200"
                            ),
                            "location": (
                                f"{resource_type}/{logical_id}/_history/{version.version}"
                            ),
                            "etag": f'W/"{version.version}"',
                            "lastModified": version.recorded_at.isoformat().replace("+00:00", "Z"),
                        },
                    }
                    for version in versions
                ],
            }
        )


class ResourceVersionView(FhirAPIView):
    def get(
        self,
        request: Request,
        resource_type: str,
        logical_id: str,
        version: int,
    ) -> Response:
        tenant = tenant_for_request(request)
        stored = read_resource_version(
            authorization=authorization_for_request(
                request, Action.VREAD, resource_type, logical_id, version
            ),
            tenant=tenant,
            resource_type=resource_type,
            logical_id=logical_id,
            version=version,
        )
        if stored.is_deleted:
            return fhir_response(
                operation_outcome("deleted", "FHIR resource version is a deletion tombstone"),
                response_status=status.HTTP_410_GONE,
                headers=version_headers(
                    resource_type,
                    logical_id,
                    stored.version,
                    stored.recorded_at,
                ),
            )
        return fhir_response(
            stored.payload,
            headers=version_headers(
                resource_type,
                logical_id,
                stored.version,
                stored.recorded_at,
            ),
        )
