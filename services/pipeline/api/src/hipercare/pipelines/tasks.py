"""Only the fixed-data, no-model plugin is registered in the application worker."""

from uuid import UUID

from celery import shared_task

from hipercare.jobs.models import AsyncJob
from hipercare.jobs.services import claim_job, mark_job_failed
from hipercare.jobs.task_base import AuthoritativeJobTask

from .models import PipelineRun
from .services import execute_step, finish_run


@shared_task(
    bind=True,
    base=AuthoritativeJobTask,
    name="hipercare.pipelines.synthetic.v1",
    ignore_result=True,
    acks_late=True,
    reject_on_worker_lost=True,
    soft_time_limit=45,
    time_limit=60,
    max_retries=0,
)
def run_synthetic_pipeline(self, *, job_id, tenant_id, correlation_id):
    try:
        job_id, tenant_id, correlation_id = UUID(job_id), UUID(tenant_id), UUID(correlation_id)
        dispatch_id = UUID(str(self.request.id))
    except ValueError, TypeError, AttributeError:
        return
    job = claim_job(
        job_id=job_id,
        tenant_id=tenant_id,
        correlation_id=correlation_id,
        dispatch_id=dispatch_id,
        expected_job_type=AsyncJob.Type.SYNTHETIC_PIPELINE_V1,
    )
    if job is None:
        return
    try:
        run = PipelineRun.objects.get(job=job)
        for key in ("validate-input", "compose-draft"):
            if not execute_step(run_id=run.id, dispatch_id=dispatch_id, step_key=key):
                return
        finish_run(run_id=run.id, dispatch_id=dispatch_id)
    except Exception:
        mark_job_failed(
            job_id=job.id,
            tenant_id=tenant_id,
            dispatch_id=dispatch_id,
            classification=AsyncJob.ErrorClassification.PERMANENT,
            error_code="synthetic_pipeline_failed",
            source="celery",
        )
