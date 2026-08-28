/**
 * Generated from packages/contracts/openapi/hipercare-core-v1.yaml.
 * Do not edit by hand; run `pnpm generate:contracts`.
 */
export interface components {
  schemas: {
    AsyncJobResponse: {
      id: string;
      job_type: components["schemas"]["JobTypeEnum"];
      state: components["schemas"]["StateEnum"];
      progress: number;
      correlation_id: string;
      attempt_count: number;
      manual_retry_count: number;
      error_classification: components["schemas"]["ErrorClassificationEnum"];
      error_code: string;
      output_reference: string;
      review_state: components["schemas"]["ReviewStateEnum"];
      created_at: string;
      updated_at: string;
      started_at: string | null;
      finished_at: string | null;
      status_url: string;
    };
    DocumentProcessingJobRequest: {
      organization_id: string;
      idempotency_key: string;
      input_reference: string;
    };
    HealthResponse: {
      service: string;
      status: components["schemas"]["StatusEnum"];
      version: string;
    };
    MembershipContext: {
      organization_id: string;
      organization_name: string;
      role: components["schemas"]["RoleEnum"];
      deployment_configured: boolean;
      deployment_mode: components["schemas"]["DeploymentModeEnum"] | null;
      care_setting_profile: components["schemas"]["CareSettingProfileEnum"] | null;
      repository_key: string | null;
      jurisdiction_code: string | null;
      country_pack_version: string | null;
      configuration_version: number | null;
      capabilities: components["schemas"]["CapabilitiesEnum"][];
    };
    CurrentUserResponse: {
      id: string;
      email: string;
      memberships: components["schemas"]["MembershipContext"][];
    };
    RoleEnum: "physician" | "nurse" | "reviewer" | "administrator" | "patient";
    DeploymentModeEnum: "native" | "connected";
    CareSettingProfileEnum:
      | "solo"
      | "clinic"
      | "hospital_connected"
      | "hospital_native";
    CapabilitiesEnum:
      | "patients.read"
      | "encounters.outpatient"
      | "encounters.inpatient"
      | "scheduling"
      | "clinical-documents"
      | "orders"
      | "results"
      | "laboratory"
      | "imaging"
      | "nursing"
      | "pharmacy"
      | "billing"
      | "ai.documentation"
      | "ai.extraction"
      | "ai.diagnostics"
      | "external-ehr"
      | "break-glass"
      | "patient-portal";
    StatusEnum: "ok";
    JobTypeEnum: "ai_draft_documentation_v1" | "document_text_extraction_v1";
    StateEnum:
      | "queued"
      | "running"
      | "succeeded"
      | "failed"
      | "cancelled"
      | "needs_review";
    ErrorClassificationEnum: "" | "transient" | "permanent";
    ReviewStateEnum: "not_required" | "pending" | "accepted" | "rejected";
  };
}
