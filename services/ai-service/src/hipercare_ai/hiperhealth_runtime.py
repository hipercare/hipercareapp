from __future__ import annotations

from collections.abc import Callable, Mapping
from importlib import metadata
from typing import Any

from .schemas import (
    HiperHealthRuntimeStatus,
    HiperHealthStageRequest,
    StageEnvelopeValidationReport,
)

PINNED_HIPERHEALTH_VERSION = "0.7.0"
SUPPORTED_STAGES = (
    "screening",
    "intake",
    "diagnosis",
    "exam",
    "treatment",
    "prescription",
)


def installed_hiperhealth_version() -> str | None:
    try:
        return metadata.version("hiperhealth")
    except metadata.PackageNotFoundError:
        return None


def runtime_status(*, execution_enabled: bool) -> HiperHealthRuntimeStatus:
    installed = installed_hiperhealth_version()
    return HiperHealthRuntimeStatus(
        installed_version=installed,
        available=installed == PINNED_HIPERHEALTH_VERSION,
        execution_enabled=execution_enabled,
        supported_stages=list(SUPPORTED_STAGES),
    )


def validate_stage_envelope(
    request: HiperHealthStageRequest,
    *,
    execution_enabled: bool,
    approved_stages: frozenset[str],
    approved_pipeline_versions: frozenset[str],
) -> StageEnvelopeValidationReport:
    installed = installed_hiperhealth_version()
    failures: list[str] = []
    if not execution_enabled:
        failures.append("execution_disabled")
    if installed != PINNED_HIPERHEALTH_VERSION:
        failures.append("runtime_version_unavailable")
    if request.stage not in approved_stages:
        failures.append("stage_not_approved")
    if request.pipeline_version not in approved_pipeline_versions:
        failures.append("pipeline_version_not_approved")
    return StageEnvelopeValidationReport(
        valid=not failures,
        runtime_version=installed,
        failures=failures,
    )


class HiperHealthExecutionError(RuntimeError):
    pass


class HiperHealthExecutor:
    """Narrow in-process wrapper. It is never exposed directly to n8n or clients."""

    def __init__(
        self,
        *,
        runner_factory: Callable[[], Any] | None = None,
        context_type: Callable[..., Any] | None = None,
        stage_type: Any | None = None,
    ) -> None:
        supplied_dependencies = (runner_factory, context_type, stage_type)
        if any(value is not None for value in supplied_dependencies) and not all(
            value is not None for value in supplied_dependencies
        ):
            raise ValueError("Executor dependencies must be supplied together")
        if runner_factory is None:
            if installed_hiperhealth_version() != PINNED_HIPERHEALTH_VERSION:
                raise HiperHealthExecutionError("Pinned HiperHealth runtime is unavailable")
            from hiperhealth.pipeline import PipelineContext, Stage, create_default_runner

            runner_factory = create_default_runner
            context_type = PipelineContext
            stage_type = Stage
        if runner_factory is None or context_type is None or stage_type is None:
            raise HiperHealthExecutionError("HiperHealth executor initialization failed")
        self._runner = runner_factory()
        self._context_type = context_type
        self._stage_type = stage_type

    def execute(
        self,
        *,
        stage: str,
        patient_snapshot: Mapping[str, object],
        language: str,
        session_id: str,
    ) -> dict[str, object]:
        if stage not in SUPPORTED_STAGES:
            raise HiperHealthExecutionError("Unsupported HiperHealth stage")
        context = self._context_type(
            patient=dict(patient_snapshot),
            language=language,
            session_id=session_id,
        )
        result = self._runner.run(self._stage_type(stage), context)
        output = result.model_dump(mode="json")
        if not isinstance(output, dict):
            raise HiperHealthExecutionError("HiperHealth returned an invalid context")
        return output
