from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class EvidenceReference(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: UUID
    locator: str = Field(min_length=1, max_length=240)


class DraftRecommendation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0.0"]
    recommendation_id: UUID
    use_case: str = Field(pattern=r"^[a-z][a-z0-9_]{2,63}$")
    summary: str = Field(min_length=1, max_length=4000)
    evidence: list[EvidenceReference] = Field(max_length=100)
    limitations: list[str] = Field(max_length=50)
    missing_data: list[str] = Field(max_length=50)
    confidence: Literal["low", "moderate", "high", "abstain"]


class ValidationReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    valid: bool
    validator_version: Literal["foundation-1.0.0"] = "foundation-1.0.0"
    failures: list[str]


class HiperHealthStageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["2.0.0"]
    job_id: UUID
    tenant_id: UUID
    correlation_id: UUID
    stage: Literal["screening", "intake", "diagnosis", "exam", "treatment", "prescription"]
    pipeline_version: str = Field(pattern=r"^[a-z0-9][a-z0-9._-]{0,79}$")
    idempotency_key: str = Field(min_length=16, max_length=200)


class HiperHealthRuntimeStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_version: Literal["0.7.0"] = "0.7.0"
    installed_version: str | None
    available: bool
    execution_enabled: bool
    supported_stages: list[str]


class StageEnvelopeValidationReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    valid: bool
    validator_version: Literal["stage-envelope-1.0.0"] = "stage-envelope-1.0.0"
    runtime_version: str | None
    failures: list[str]
