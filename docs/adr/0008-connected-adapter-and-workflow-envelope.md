# ADR 0008: Disabled OpenEMR adapter and n8n envelope foundation

- Status: Superseded in part by ADR 0010; existing code is historical and synthetic-only
- Date: 2026-08-18

## Context

ADR 0007 selects OpenEMR 8.2.0 and private n8n orchestration for the first
Connected pilot. The repository needs testable adapter and job boundaries
without creating real EHR connectivity, enabling a clinical workflow, storing
credentials, or letting n8n receive clinical content.

## Decision

### Country-pack selection

- An active deployment pins an exact jurisdiction code and country-pack
  version. The only registered pairs are `us/foundation-1` and
  `bo/foundation-1`; there is no `latest` fallback.
- Foundation packs contain identity and lifecycle metadata only. They do not
  claim approved legal, consent, retention, terminology, or clinical content.
- Configurations created before this requirement are deactivated during
  migration. Unknown, incomplete, or inactive configuration yields no client
  capabilities.

### OpenEMR adapter boundary

- The first adapter key is `openemr-8-2`, pinned to adapter version
  `foundation-1` and FHIR R4 version `4.0.1`.
- `ExternalRepositoryConfiguration` stores only non-secret metadata: an HTTPS
  FHIR base URL without user information or query parameters, an external
  organization identifier, and a secret-manager service-identity alias. It
  never stores an access token, client secret, or OpenEMR credential.
- Activation requires a matching active Connected deployment, an approved
  conformance record for the exact adapter/FHIR versions and operations, and
  the deployment-level external-EHR flag. The flag is off by default.
- The adapter is read-only. It resolves tenant-scoped local patient/encounter
  keys through explicit external-resource links, requires synchronized link
  state and matching source versions, verifies FHIR Patient/Encounter and
  organization references, and emits a hashed source-version manifest.
- The exact synthetic operation and field target is recorded in
  [`../interoperability/openemr-8.2-foundation-conformance.md`](../interoperability/openemr-8.2-foundation-conformance.md).
- The repository contains only a protocol and deterministic, network-free test
  transport. No authenticated HTTP/SMART transport is implemented, so real
  OpenEMR connectivity remains impossible.

### n8n lifecycle boundary

- Django creates a `WorkflowJob` and versioned outbox event in one transaction.
  The n8n event contains only an opaque job ID, idempotency key, requested
  action, exact workflow/stage/pipeline versions, and a fixed callback route.
- Versioned JSON schemas separately define job request and sanitized lifecycle
  callback envelopes. Callback payloads can report only started, succeeded, or
  failed plus a validated error code and retryability; they cannot carry a
  clinical result.
- `external-integration-router-1` resolves through a code registry to the exact
  inactive n8n workflow ID, job kind, and action. Unknown versions or
  mismatched parameters are rejected rather than routed to a nearby workflow.
- Creating this synthetic job/outbox envelope is permitted only by the test/CI
  setting. Development, staging, and production templates deny enqueue.
- Authenticated callbacks will be applied through a replay-safe receipt and a
  locked job state transition. This domain service does not expose an HTTP
  endpoint; service authentication, signature verification, timestamp/replay
  window, and rate limiting remain required before ingress exists.
- The canonical n8n skeleton is inactive, credential-free, disables success
  and failure execution-data retention, and returns a fail-closed response. It
  performs no clinical or AI work. Application-internal AI and document jobs
  are outside n8n and use the Celery boundary recorded in ADR 0009.

## Consequences

- Adapter mapping, tenant isolation, version conflict, reconciliation, job
  idempotency, and callback state behavior can be tested with synthetic data.
- Selecting OpenEMR and n8n no longer means that either system is implicitly
  enabled.
- The next external-integration slice must implement authenticated SMART/FHIR
  transport and signed callback ingress as separately reviewed boundaries.
- Clinical encounter fields, country rules, and AI execution remain outside
  this implementation.
