from __future__ import annotations

from django.conf import settings

from hipercare.jobs.models import AsyncJob


class DocumentProcessingDisabled(RuntimeError):
    """Raised with a non-sensitive message when no approved extractor is active."""


def process_synthetic_document(job: AsyncJob) -> str:
    """Return a deterministic opaque result reference without loading document content."""
    if not settings.HIPERCARE_ALLOW_SYNTHETIC_DOCUMENT_PROCESSING:
        raise DocumentProcessingDisabled("synthetic_document_processing_disabled")
    if not job.input_reference.startswith("urn:hipercare:synthetic-document:"):
        raise DocumentProcessingDisabled("unsupported_document_reference")
    return f"urn:hipercare:synthetic-document-result:{job.id}"
