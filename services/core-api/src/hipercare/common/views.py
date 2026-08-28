from django.db import connection
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from hipercare.capabilities.models import DeploymentConfiguration
from hipercare.capabilities.services import effective_capabilities, usable_configuration

from .serializers import CurrentUserResponseSerializer, HealthResponseSerializer


class HealthView(APIView):
    authentication_classes: tuple[type, ...] = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        operation_id="platform_health",
        tags=["platform"],
        responses={200: HealthResponseSerializer},
    )
    def get(self, request: object) -> Response:
        return Response({"service": "core-api", "status": "ok", "version": "v1"})


class ReadinessView(APIView):
    authentication_classes: tuple[type, ...] = ()
    permission_classes = (AllowAny,)

    @extend_schema(
        operation_id="platform_readiness",
        tags=["platform"],
        responses={
            200: OpenApiResponse(description="Dependencies ready"),
            503: OpenApiResponse(description="Not ready"),
        },
    )
    def get(self, request: object) -> Response:
        try:
            connection.ensure_connection()
        except Exception:
            return Response(
                {"service": "core-api", "status": "degraded"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({"service": "core-api", "status": "ok"})


class MeView(APIView):
    @extend_schema(
        operation_id="current_user",
        tags=["identity"],
        responses={200: CurrentUserResponseSerializer},
    )
    def get(self, request: object) -> Response:
        user = request.user
        active_memberships = list(
            user.hipercare_memberships.filter(is_active=True).select_related("organization")
        )
        configurations = {
            item.organization_id: item
            for item in DeploymentConfiguration.objects.filter(
                organization_id__in=[
                    membership.organization_id for membership in active_memberships
                ]
            )
        }
        memberships = []
        for membership in active_memberships:
            configuration = configurations.get(membership.organization_id)
            active_configuration = usable_configuration(configuration)
            memberships.append(
                {
                    "organization_id": str(membership.organization_id),
                    "organization_name": membership.organization.name,
                    "role": membership.role,
                    "deployment_configured": active_configuration is not None,
                    "deployment_mode": active_configuration.mode if active_configuration else None,
                    "care_setting_profile": active_configuration.profile
                    if active_configuration
                    else None,
                    "repository_key": active_configuration.repository_key
                    if active_configuration
                    else None,
                    "jurisdiction_code": active_configuration.jurisdiction_code
                    if active_configuration
                    else None,
                    "country_pack_version": active_configuration.country_pack_version
                    if active_configuration
                    else None,
                    "configuration_version": active_configuration.config_version
                    if active_configuration
                    else None,
                    "capabilities": effective_capabilities(membership, active_configuration),
                }
            )
        return Response({"id": str(user.pk), "email": user.email, "memberships": memberships})
