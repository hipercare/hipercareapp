from django.urls import path
from drf_spectacular.views import SpectacularAPIView
from hipercare.common.views import HealthView, MeView, ReadinessView
from hipercare.jobs.views import (
    AsyncJobCancelView,
    AsyncJobDetailView,
    AsyncJobRetryView,
    DocumentProcessingJobCreateView,
)
from hipercare.pipelines.views import (
    SyntheticRunCreateView,
    SyntheticRunDetailView,
    SyntheticRunPromotionView,
    SyntheticRunReviewView,
)

urlpatterns = [
    path(
        "api/v1/synthetic-pipeline-runs/",
        SyntheticRunCreateView.as_view(),
        name="synthetic-run-create",
    ),
    path(
        "api/v1/synthetic-pipeline-runs/<uuid:run_id>/",
        SyntheticRunDetailView.as_view(),
        name="synthetic-run-detail",
    ),
    path(
        "api/v1/synthetic-pipeline-runs/<uuid:run_id>/review/",
        SyntheticRunReviewView.as_view(),
        name="synthetic-run-review",
    ),
    path(
        "api/v1/synthetic-pipeline-runs/<uuid:run_id>/promote/",
        SyntheticRunPromotionView.as_view(),
        name="synthetic-run-promote",
    ),
    path("api/v1/health/", HealthView.as_view(), name="health"),
    path("api/v1/ready/", ReadinessView.as_view(), name="ready"),
    path("api/v1/me/", MeView.as_view(), name="me"),
    path(
        "api/v1/document-processing-jobs/",
        DocumentProcessingJobCreateView.as_view(),
        name="document-processing-job-create",
    ),
    path("api/v1/jobs/<uuid:job_id>/", AsyncJobDetailView.as_view(), name="async-job-detail"),
    path(
        "api/v1/jobs/<uuid:job_id>/cancel/",
        AsyncJobCancelView.as_view(),
        name="async-job-cancel",
    ),
    path(
        "api/v1/jobs/<uuid:job_id>/retry/",
        AsyncJobRetryView.as_view(),
        name="async-job-retry",
    ),
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
]
