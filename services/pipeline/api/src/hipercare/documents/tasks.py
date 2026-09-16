from __future__ import annotations

import logging
import secrets
from uuid import UUID

from billiard.exceptions import SoftTimeLimitExceeded
from celery import shared_task

from hipercare.audit.context import correlation_id as correlation_id_context
from hipercare.audit.context import set_correlation_id
from hipercare.jobs.models import AsyncJob
from hipercare.jobs.services import (
    advance_job,
    claim_job,
    complete_job_for_review,
    mark_job_failed,
    prepare_job_retry,
)
from hipercare.jobs.task_base import AuthoritativeJobTask

from .processor import DocumentProcessingDisabled, process_synthetic_document

logger = logging.getLogger(__name__)


class TransientDocumentProcessingError(RuntimeError):
    """Internal retry signal whose message must remain a sanitized code."""


@shared_task(
    bind=True,
    base=AuthoritativeJobTask,
    name="hipercare.documents.extract_text.v1",
    ignore_result=True,
    acks_late=True,
    reject_on_worker_lost=True,
    max_retries=3,
    soft_time_limit=45,
    time_limit=60,
)
def extract_document_text(
    self: object,
    *,
    job_id: str,
    tenant_id: str,
    correlation_id: str,
) -> None:
    try:
        parsed_job_id = UUID(job_id)
        parsed_tenant_id = UUID(tenant_id)
        parsed_correlation_id = UUID(correlation_id)
        dispatch_id = UUID(str(self.request.id))
    except AttributeError, TypeError, ValueError:
        logger.error("Rejected malformed document task envelope")
        return

    token = set_correlation_id(str(parsed_correlation_id))
    try:
        job = claim_job(
            job_id=parsed_job_id,
            tenant_id=parsed_tenant_id,
            correlation_id=parsed_correlation_id,
            dispatch_id=dispatch_id,
            expected_job_type=AsyncJob.Type.DOCUMENT_TEXT_EXTRACTION_V1,
        )
        if job is None:
            return
        if not advance_job(
            job_id=parsed_job_id,
            tenant_id=parsed_tenant_id,
            dispatch_id=dispatch_id,
            progress=25,
        ):
            return
        try:
            output_reference = process_synthetic_document(job)
        except DocumentProcessingDisabled:
            mark_job_failed(
                job_id=parsed_job_id,
                tenant_id=parsed_tenant_id,
                dispatch_id=dispatch_id,
                classification=AsyncJob.ErrorClassification.PERMANENT,
                error_code="document_processing_disabled",
                source="celery",
            )
            return
        except SoftTimeLimitExceeded, TransientDocumentProcessingError:
            if self.request.retries >= self.max_retries:
                mark_job_failed(
                    job_id=parsed_job_id,
                    tenant_id=parsed_tenant_id,
                    dispatch_id=dispatch_id,
                    classification=AsyncJob.ErrorClassification.TRANSIENT,
                    error_code="document_processing_retries_exhausted",
                    source="celery",
                )
                return
            prepare_job_retry(
                job_id=parsed_job_id,
                tenant_id=parsed_tenant_id,
                dispatch_id=dispatch_id,
                error_code="document_processing_retry",
            )
            countdown = min(60, (2 ** (self.request.retries + 1)) + secrets.randbelow(3))
            raise self.retry(
                exc=TransientDocumentProcessingError("document_processing_retry"),
                countdown=countdown,
            ) from None
        except Exception:
            logger.error("Document task failed job_id=%s", parsed_job_id)
            mark_job_failed(
                job_id=parsed_job_id,
                tenant_id=parsed_tenant_id,
                dispatch_id=dispatch_id,
                classification=AsyncJob.ErrorClassification.PERMANENT,
                error_code="document_processing_failed",
                source="celery",
            )
            return

        if not advance_job(
            job_id=parsed_job_id,
            tenant_id=parsed_tenant_id,
            dispatch_id=dispatch_id,
            progress=90,
        ):
            return
        complete_job_for_review(
            job_id=parsed_job_id,
            tenant_id=parsed_tenant_id,
            dispatch_id=dispatch_id,
            output_reference=output_reference,
        )
    finally:
        correlation_id_context.reset(token)
