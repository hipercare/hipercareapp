from uuid import UUID

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.middleware.csrf import get_token
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework.exceptions import APIException, NotFound, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from hipercare.jobs.operations import CapacityExceeded

from .models import PipelineDraft, PipelineRun, ReviewDecision
from .parsers import SyntheticCommandParser
from .policy import authorize_run
from .serializers import (
    SyntheticReviewRequestSerializer,
    SyntheticRunRequestSerializer,
    SyntheticRunResponseSerializer,
)
from .services import PipelineConflict, create_run, lock_run, promote_proposal, review_run


class Conflict(APIException):
    status_code = 409
    default_detail = "Synthetic pipeline conflict; refresh before retrying"


def representation(run):
    draft = PipelineDraft.objects.filter(run=run).first()
    review = ReviewDecision.objects.filter(run=run).first()
    return SyntheticRunResponseSerializer(
        {
            "id": run.id,
            "job_id": run.job_id,
            "revision": run.revision,
            "state": run.job.state,
            "review_state": run.job.review_state,
            "classification": "synthetic-only",
            "clinical_promotion_enabled": False,
            "model_execution_enabled": False,
            "draft": draft.content if draft else None,
            "review_action": review.action if review else None,
            "reviewed_statement": review.statement if review else None,
            "proposal_status": "blocked" if review and review.action != "reject" else None,
            "error_code": run.job.error_code,
        }
    ).data


class SyntheticView(APIView):
    parser_classes = (SyntheticCommandParser,)

    def handle_exception(self, exc):
        if isinstance(exc, CapacityExceeded):
            return Response(
                {"detail": "Pending job capacity reached"},
                status=429,
                headers={"Retry-After": "60"},
            )
        if isinstance(exc, PipelineConflict):
            exc = Conflict()
        elif isinstance(exc, PermissionDenied | PipelineRun.DoesNotExist | Http404):
            exc = NotFound("Synthetic run unavailable")
        elif isinstance(exc, ValueError):
            exc = ValidationError("Invalid synthetic request")
        return super().handle_exception(exc)

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        response["Vary"] = "Cookie"
        return response


class SyntheticRunCreateView(SyntheticView):
    @extend_schema(
        operation_id="synthetic_pipeline_create",
        tags=["synthetic-pipelines"],
        request=SyntheticRunRequestSerializer,
        responses={202: SyntheticRunResponseSerializer},
    )
    def post(self, request):
        serializer = SyntheticRunRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            run, _ = create_run(user=request.user, **serializer.validated_data)
            return Response(representation(run), status=202)


class SyntheticRunDetailView(SyntheticView):
    @extend_schema(
        operation_id="synthetic_pipeline_retrieve",
        tags=["synthetic-pipelines"],
        responses={200: SyntheticRunResponseSerializer},
    )
    def get(self, request, run_id: UUID):
        with transaction.atomic():
            run = lock_run(run_id)
            authorize_run(user=request.user, run=run)
            get_token(request)  # Safe authenticated GET sets the same-origin session CSRF cookie.
            return Response(representation(run))


class SyntheticRunReviewView(SyntheticView):
    @extend_schema(
        operation_id="synthetic_pipeline_review",
        tags=["synthetic-pipelines"],
        request=SyntheticReviewRequestSerializer,
        responses={
            200: SyntheticRunResponseSerializer,
            409: OpenApiResponse(description="Stale or conflicting review"),
        },
    )
    def post(self, request, run_id: UUID):
        serializer = SyntheticReviewRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with transaction.atomic():
            review_run(user=request.user, run_id=run_id, **serializer.validated_data)
            return Response(representation(lock_run(run_id)))


class SyntheticRunPromotionView(SyntheticView):
    @extend_schema(
        operation_id="synthetic_pipeline_promotion_disabled",
        tags=["synthetic-pipelines"],
        request=None,
        responses={409: OpenApiResponse(description="Clinical promotion is disabled")},
    )
    def post(self, request, run_id: UUID):
        promote_proposal(user=request.user, run_id=run_id)
