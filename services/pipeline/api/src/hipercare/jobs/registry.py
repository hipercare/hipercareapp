from __future__ import annotations

from dataclasses import dataclass

from hipercare.capabilities.models import Capability

from .models import AsyncJob


@dataclass(frozen=True, slots=True)
class JobDefinition:
    job_type: str
    task_name: str
    queue: str
    required_capabilities: frozenset[str]
    max_manual_retries: int


DOCUMENT_TEXT_EXTRACTION_V1 = JobDefinition(
    job_type=AsyncJob.Type.DOCUMENT_TEXT_EXTRACTION_V1,
    task_name="hipercare.documents.extract_text.v1",
    queue="documents",
    required_capabilities=frozenset({Capability.CLINICAL_DOCUMENTS, Capability.AI_EXTRACTION}),
    max_manual_retries=3,
)

SYNTHETIC_PIPELINE_V1 = JobDefinition(
    job_type=AsyncJob.Type.SYNTHETIC_PIPELINE_V1,
    task_name="hipercare.pipelines.synthetic.v1",
    queue="documents",  # Existing private application queue; never the AI runtime.
    required_capabilities=frozenset(),
    max_manual_retries=3,
)

JOB_DEFINITIONS = {
    item.job_type: item for item in (DOCUMENT_TEXT_EXTRACTION_V1, SYNTHETIC_PIPELINE_V1)
}


def resolve_job_definition(job_type: str) -> JobDefinition:
    try:
        return JOB_DEFINITIONS[job_type]
    except KeyError as exc:
        raise ValueError("Unsupported asynchronous job type") from exc
