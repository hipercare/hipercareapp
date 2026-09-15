from __future__ import annotations

from dataclasses import dataclass


class UnsupportedWorkflowVersion(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class WorkflowDefinition:
    version: str
    n8n_workflow_id: str
    job_kind: str
    requested_action: str
    stage_key: str
    status: str


EXTERNAL_INTEGRATION_ROUTER = WorkflowDefinition(
    version="external-integration-router-1",
    n8n_workflow_id="hcExternalIntegrationV1",
    job_kind="ehr_import_coordination",
    requested_action="coordinate_import",
    stage_key="",
    status="inactive-skeleton",
)

WORKFLOW_DEFINITIONS = {EXTERNAL_INTEGRATION_ROUTER.version: EXTERNAL_INTEGRATION_ROUTER}


def resolve_workflow(version: str) -> WorkflowDefinition:
    try:
        return WORKFLOW_DEFINITIONS[version]
    except KeyError as exc:
        raise UnsupportedWorkflowVersion(f"Unsupported workflow version: {version}") from exc
