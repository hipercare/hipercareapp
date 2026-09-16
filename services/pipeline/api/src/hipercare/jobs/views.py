from __future__ import annotations

from uuid import UUID

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.core.exceptions import ValidationError as DjangoValidationError
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import serializers, status
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from hipercare.organizations.models import Organization

from .models import AsyncJob
from .operations import CapacityExceeded
from .serializers import AsyncJobResponseSerializer, DocumentProcessingJobRequestSerializer
from .services import (
    authorize_job_access,
    create_document_processing_job,
    request_job_cancellation,
    retry_failed_job,
)


def _authorized_job(user: object, job_id: UUID) -> AsyncJob:
    job = get_object_or_404(
        AsyncJob.objects.select_related("organization", "requested_by"),
        id=job_id,
    )
    try:
        authorize_job_access(user=user, job=job)
    except DjangoPermissionDenied as exc:
        raise NotFound("Job was not found") from exc
    return job


class DocumentProcessingJobCreateView(APIView):
    @extend_schema(
        operation_id="document_processing_job_create",
        tags=["jobs"],
        request=DocumentProcessingJobRequestSerializer,
        responses={
            202: AsyncJobResponseSerializer,
            400: OpenApiResponse(description="Invalid or disabled request"),
            403: OpenApiResponse(description="Not authorized"),
        },
    )
    def post(self, request: object) -> Response:
        serializer = DocumentProcessingJobRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = get_object_or_404(
            Organization.objects.filter(is_active=True),
            id=serializer.validated_data["organization_id"],
        )
        try:
            job, _ = create_document_processing_job(
                user=request.user,
                organization=organization,
                idempotency_key=serializer.validated_data["idempotency_key"],
                input_reference=serializer.validated_data["input_reference"],
            )
        except CapacityExceeded:
            return Response(
                {"detail": "Pending job capacity reached"},
                status=429,
                headers={"Retry-After": "60"},
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc
        data = AsyncJobResponseSerializer(job).data
        return Response(
            data,
            status=status.HTTP_202_ACCEPTED,
            headers={"Location": data["status_url"]},
        )


class AsyncJobDetailView(APIView):
    @extend_schema(
        operation_id="async_job_retrieve",
        tags=["jobs"],
        responses={200: AsyncJobResponseSerializer, 404: OpenApiResponse(description="Not found")},
    )
    def get(self, request: object, job_id: UUID) -> Response:
        job = _authorized_job(request.user, job_id)
        return Response(AsyncJobResponseSerializer(job).data)


class AsyncJobCancelView(APIView):
    @extend_schema(
        operation_id="async_job_cancel",
        tags=["jobs"],
        request=None,
        responses={202: AsyncJobResponseSerializer, 404: OpenApiResponse(description="Not found")},
    )
    def post(self, request: object, job_id: UUID) -> Response:
        _authorized_job(request.user, job_id)
        job = request_job_cancellation(user=request.user, job_id=job_id)
        return Response(AsyncJobResponseSerializer(job).data, status=status.HTTP_202_ACCEPTED)


class AsyncJobRetryView(APIView):
    @extend_schema(
        operation_id="async_job_retry",
        tags=["jobs"],
        request=None,
        responses={
            202: AsyncJobResponseSerializer,
            400: OpenApiResponse(description="Job is not retryable"),
            404: OpenApiResponse(description="Not found"),
        },
    )
    def post(self, request: object, job_id: UUID) -> Response:
        _authorized_job(request.user, job_id)
        try:
            job = retry_failed_job(user=request.user, job_id=job_id)
        except CapacityExceeded:
            return Response(
                {"detail": "Pending job capacity reached"},
                status=429,
                headers={"Retry-After": "60"},
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError(exc.messages) from exc
        return Response(AsyncJobResponseSerializer(job).data, status=status.HTTP_202_ACCEPTED)
