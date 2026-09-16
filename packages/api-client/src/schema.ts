// Generated from hipercare-core-v1.yaml; do not edit.
// Run scripts/generate-pipeline-client.py. Formatting is generator-owned.
export interface components {
  schemas: {
    "AsyncJobResponse": { "id": string; "job_type": (components["schemas"]["JobTypeEnum"]); "state": (components["schemas"]["AsyncJobResponseStateEnum"]); "progress": number; "correlation_id": string; "attempt_count": number; "manual_retry_count": number; "error_classification": (components["schemas"]["ErrorClassificationEnum"]) | (components["schemas"]["BlankEnum"]); "error_code": string; "output_reference": string; "review_state": (components["schemas"]["AsyncJobResponseReviewStateEnum"]); "created_at": string; "updated_at": string; "started_at": string | null; "finished_at": string | null; "status_url": string; };
    "AsyncJobResponseReviewStateEnum": "not_required" | "pending" | "accepted" | "rejected";
    "AsyncJobResponseStateEnum": "queued" | "running" | "succeeded" | "failed" | "cancelled" | "needs_review";
    "BlankEnum": "";
    "CapabilitiesEnum": "patients.read" | "encounters.outpatient" | "encounters.inpatient" | "scheduling" | "clinical-documents" | "orders" | "results" | "laboratory" | "imaging" | "nursing" | "pharmacy" | "billing" | "ai.documentation" | "ai.extraction" | "ai.diagnostics" | "external-ehr" | "break-glass" | "patient-portal";
    "CareSettingProfileEnum": "solo" | "clinic" | "hospital_connected" | "hospital_native";
    "ClassificationEnum": "synthetic-only";
    "CurrentUserResponse": { "id": string; "email": string; "memberships": (components["schemas"]["MembershipContext"])[]; };
    "DeploymentModeEnum": "native" | "connected";
    "DocumentProcessingJobRequest": { "organization_id": string; "idempotency_key": string; "input_reference": string; };
    "ErrorClassificationEnum": "transient" | "permanent";
    "HealthResponse": { "service": string; "status": components["schemas"]["HealthResponseStatusEnum"]; "version": string; };
    "HealthResponseStatusEnum": "ok";
    "JobTypeEnum": "synthetic_pipeline_v1" | "ai_draft_documentation_v1" | "document_text_extraction_v1";
    "MembershipContext": { "organization_id": string; "organization_name": string; "role": components["schemas"]["RoleEnum"]; "deployment_configured": boolean; "deployment_mode": (components["schemas"]["DeploymentModeEnum"]) | (components["schemas"]["NullEnum"]); "care_setting_profile": (components["schemas"]["CareSettingProfileEnum"]) | (components["schemas"]["NullEnum"]); "repository_key": string | null; "jurisdiction_code": string | null; "country_pack_version": string | null; "configuration_version": number | null; "capabilities": (components["schemas"]["CapabilitiesEnum"])[]; };
    "NullEnum": null;
    "ProposalStatusEnum": "blocked";
    "RoleEnum": "physician" | "nurse" | "reviewer" | "administrator" | "patient";
    "SyntheticDraftResponse": { "schema_version": string; "status": components["schemas"]["SyntheticDraftResponseStatusEnum"]; "classification": components["schemas"]["ClassificationEnum"]; "statement": components["schemas"]["SyntheticDraftStatementEnum"]; "input_hash": string; "pipeline_version": string; "plugin_version": string; "policy_version": string; "validator_version": string; "model_version": string | null; "prompt_version": string | null; "evidence_references": (string)[]; };
    "SyntheticDraftResponseStatusEnum": "needs_review";
    "SyntheticDraftStatementEnum": "demo_unchecked";
    "SyntheticReviewActionEnum": "accept" | "edit" | "reject";
    "SyntheticReviewRequest": { "idempotency_key": string; "expected_revision": number; "action": components["schemas"]["SyntheticReviewActionEnum"]; "statement": components["schemas"]["SyntheticReviewStatementEnum"]; };
    "SyntheticReviewStatementEnum": "demo_unchecked" | "demo_checked" | "demo_rejected";
    "SyntheticRunRequest": { "organization_id": string; "idempotency_key": string; };
    "SyntheticRunResponse": { "id": string; "job_id": string; "revision": number; "state": components["schemas"]["SyntheticRunResponseStateEnum"]; "review_state": components["schemas"]["SyntheticRunResponseReviewStateEnum"]; "classification": components["schemas"]["ClassificationEnum"]; "clinical_promotion_enabled": boolean; "model_execution_enabled": boolean; "draft": (components["schemas"]["SyntheticDraftResponse"]) | (null); "review_action": (components["schemas"]["SyntheticReviewActionEnum"]) | (components["schemas"]["NullEnum"]); "reviewed_statement": (components["schemas"]["SyntheticReviewStatementEnum"]) | (components["schemas"]["NullEnum"]); "proposal_status": (components["schemas"]["ProposalStatusEnum"]) | (components["schemas"]["NullEnum"]); "error_code": string; };
    "SyntheticRunResponseReviewStateEnum": "not_required" | "pending" | "accepted" | "rejected";
    "SyntheticRunResponseStateEnum": "queued" | "running" | "needs_review" | "succeeded" | "failed" | "cancelled";
  };
}
