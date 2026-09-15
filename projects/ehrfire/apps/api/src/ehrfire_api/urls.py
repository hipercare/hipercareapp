from django.urls import path

from .fhir import (
    CapabilityStatementView,
    ResourceCollectionView,
    ResourceDetailView,
    ResourceHistoryView,
    ResourceVersionView,
)
from .health import health, ready

urlpatterns = [
    path("healthz", health),
    path("readyz", ready),
    path("fhir/R5/metadata", CapabilityStatementView.as_view(), name="fhir-capability"),
    path(
        "fhir/R5/<str:resource_type>",
        ResourceCollectionView.as_view(),
        name="fhir-resource-collection",
    ),
    path(
        "fhir/R5/<str:resource_type>/<str:logical_id>",
        ResourceDetailView.as_view(),
        name="fhir-resource-detail",
    ),
    path(
        "fhir/R5/<str:resource_type>/<str:logical_id>/_history",
        ResourceHistoryView.as_view(),
        name="fhir-resource-history",
    ),
    path(
        "fhir/R5/<str:resource_type>/<str:logical_id>/_history/<int:version>",
        ResourceVersionView.as_view(),
        name="fhir-resource-version",
    ),
]
