import uuid
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import Response

from .auth import require_service_identity
from .hiperhealth_runtime import runtime_status, validate_stage_envelope
from .schemas import (
    DraftRecommendation,
    HiperHealthRuntimeStatus,
    HiperHealthStageRequest,
    StageEnvelopeValidationReport,
    ValidationReport,
)
from .settings import Settings, settings_dependency
from .validation import validate_draft

app = FastAPI(
    title="HiPerCare AI Service",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

SettingsDependency = Annotated[Settings, Depends(settings_dependency)]


@app.middleware("http")
async def correlation_id(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    supplied = request.headers.get("X-Correlation-ID", "")
    try:
        value = str(uuid.UUID(supplied))
    except ValueError, AttributeError:
        value = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Correlation-ID"] = value
    return response


@app.get("/health", tags=["platform"])
async def health() -> dict[str, str]:
    return {"service": "ai-service", "status": "ok", "version": "v1"}


@app.post(
    "/internal/v1/recommendations/validate",
    response_model=ValidationReport,
    dependencies=[Depends(require_service_identity)],
    tags=["internal"],
)
async def validate_recommendation(
    draft: DraftRecommendation,
    settings: SettingsDependency,
) -> ValidationReport:
    return validate_draft(draft, approved_use_cases=settings.approved_use_case_set)


@app.get(
    "/internal/v1/hiperhealth/runtime",
    response_model=HiperHealthRuntimeStatus,
    dependencies=[Depends(require_service_identity)],
    tags=["internal"],
)
async def hiperhealth_runtime(settings: SettingsDependency) -> HiperHealthRuntimeStatus:
    return runtime_status(execution_enabled=settings.hiperhealth_execution_enabled)


@app.post(
    "/internal/v1/hiperhealth/stages/validate-envelope",
    response_model=StageEnvelopeValidationReport,
    dependencies=[Depends(require_service_identity)],
    tags=["internal"],
)
async def validate_hiperhealth_stage_envelope(
    envelope: HiperHealthStageRequest,
    settings: SettingsDependency,
) -> StageEnvelopeValidationReport:
    return validate_stage_envelope(
        envelope,
        execution_enabled=settings.hiperhealth_execution_enabled,
        approved_stages=settings.approved_hiperhealth_stage_set,
        approved_pipeline_versions=settings.approved_pipeline_version_set,
    )
