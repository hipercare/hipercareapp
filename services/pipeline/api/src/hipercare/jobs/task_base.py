from __future__ import annotations

from uuid import UUID

from celery import Task

from .models import AsyncJob


class AuthoritativeJobTask(Task):
    """Ensure an escaped worker failure becomes sanitized PostgreSQL state."""

    abstract = True

    def on_failure(
        self,
        exc: BaseException,
        task_id: str,
        args: tuple[object, ...],
        kwargs: dict[str, object],
        einfo: object,
    ) -> None:
        del exc, args, einfo
        try:
            job_id = UUID(str(kwargs["job_id"]))
            tenant_id = UUID(str(kwargs["tenant_id"]))
            dispatch_id = UUID(task_id)
        except KeyError, TypeError, ValueError:
            return

        from .services import mark_job_failed

        mark_job_failed(
            job_id=job_id,
            tenant_id=tenant_id,
            dispatch_id=dispatch_id,
            classification=AsyncJob.ErrorClassification.TRANSIENT,
            error_code="task_execution_failed",
            source="celery",
        )
