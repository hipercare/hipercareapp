# Foundation threat model

Status: initial engineering threat model; clinical and regulatory review required.

## Assets

- tenant membership and identity mappings;
- patient and clinical records;
- consent, provenance, and append-only audit events;
- documents, images, backups, credentials, and encryption keys;
- AI inputs, evidence, drafts, evaluation results, and model budget.

## Trust boundaries

The diagram describes the **accepted target**, not the current Compose runtime.
ADRs 0012/0013 and the M00/M01 migration specification govern the transition.
Two-backend source/configuration and generic deny-all repository contracts now
exist; snapshot/provider arrows and complete policy remain unimplemented.
Existing controls below remain source-level foundations pending execution;
new access/governance controls are proposed, not clinical risk acceptance.

```mermaid
flowchart LR
  Client[Separate web or mobile client] --> Edge[Same-origin TLS edge]
  Edge --> EHR[Private EHRFire Django composition]
  Edge --> Pipeline[Private Pipeline Django composition]
  EHR --> Public[Reusable EHR core REST and access contracts]
  EHR --> Policy[Selected in-process access and private policy packages]
  EHR --> EHRData[(EHR clinical and authorization database)]
  EHR --> EHROutbox[Clinical mutation outbox]
  Pipeline --> ProductData[(Product runs drafts reviews and AsyncJob database)]
  Pipeline -->|Authenticated scoped snapshot and proposal APIs| EHR
  Pipeline --> Rabbit[Private identifier-only RabbitMQ]
  Rabbit --> Worker[Restricted non-HTTP workers]
  Worker -->|Approved job and snapshot lookup interface| Pipeline
  Worker --> Provider[Model provider only after explicit approval]
  Pipeline --> N8N[Optional approved external integration adapter]
```

Public/private source isolation, client/tenant identity, backend/workload
identity, EHR/Pipeline database roles, private extension/repository enforcement,
worker/provider egress and backup/restore are distinct trust boundaries. No
Pipeline credential can query the chart database; being in the same repository
or holding a tenant UUID grants no clinical authority. The current AI worker
has no registered clinical task or data access; arrows above are future approved
interfaces, not existing capabilities.

## Initial threats and controls

| Threat                                                     | Foundation control                                                                                                                  | Required follow-up                                                                                                      |
| ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Broken object authorization                                | Default-authenticated APIs; EMR membership scoping and cross-tenant tests                                                           | Purpose, relationship, property, and consent policy before clinical activation                                          |
| Session or token theft                                     | Same-site sessions; no browser token storage                                                                                        | Select OIDC provider, MFA, revocation, mobile secure storage                                                            |
| Tenant data leakage                                        | Organization-scoped domain keys                                                                                                     | Mandatory query scoping and PostgreSQL RLS evaluation                                                                   |
| Competing or divergent clinical truth                      | One native R5 store; immutable history; no selected external EHR                                                                    | Transactional write paths, import provenance, and explicit future integration ADR                                       |
| FHIR model and database schema drift                       | Pinned Python model dependency, generated manifests, lossless JSON versions, selected derived indexes                               | Lock official package digest; official validator, profile, round-trip, and migration-diff checks                        |
| Duplicate create or stale mutation                         | Tenant-scoped hashed idempotency records for creates; database locks and required ETags for updates/deletes; deletion tombstones    | PostgreSQL contention/retry tests and extend idempotency only to explicitly selected commands                           |
| Cross-tenant or dangling FHIR reference                    | Recursive reference validation permits only present contained targets or supported non-deleted same-tenant resources                | Profile-aware reference policies, import handling, database defense-in-depth evaluation, and concurrency tests          |
| Clinical mutation commits without a durable event          | Payload-free mutation outbox row is committed in the same transaction as version/current pointer/audit                              | Publisher claims, reconciliation, retries, dead-letter operations, metrics, and crash/redelivery tests                  |
| Capability escalation                                      | Active persisted allowlist intersected with role policy                                                                             | Purpose, relationship, consent, property, and state policies before clinical APIs                                       |
| Audit tampering                                            | Append-only application model                                                                                                       | Separate retention store and database-role restrictions                                                                 |
| Prompt injection/exfiltration                              | Structured contract, approved-use-case gate, no model calls                                                                         | Retrieval isolation, egress allowlists, injection evaluation                                                            |
| n8n becoming a PHI store                                   | Opaque versioned job envelope, private networks, execution-data retention disabled, unsafe nodes excluded                           | Signed callback ingress and workflow-specific minimum-data review                                                       |
| RabbitMQ or Flower becoming a PHI store                    | Identifier-only Celery messages, JSON-only serializer, no result backend, no public ports, nonpersistent development-only Flower    | Broker inspection test, retention/queue policy, encrypted transport, access review, and production diagnostics decision |
| Duplicate or stale task mutates the wrong job              | Tenant/correlation/dispatch validation, database locks, idempotent synthetic output, late acknowledgement, cooperative cancellation | Crash/redelivery/load tests, stage-level idempotency for every external side effect                                     |
| Database commit succeeds but task is not published         | Post-commit publisher confirms and sanitized publish failure state                                                                  | Transactional outbox/reconciliation and stuck-job alert before production                                               |
| Forged or replayed workflow callback                       | No callback endpoint; receipt uniqueness and locked state transitions                                                               | Workload authentication, signature, timestamp/replay window, and rate-limit tests before ingress                        |
| Wrong country policy selected                              | Exact `us`/`bo` foundation pack pin; unknown/unversioned configurations yield no capabilities                                       | Reviewed versioned legal, consent, retention, terminology, and clinical pack content                                    |
| HiperHealth or model mutates chart                         | No AI HTTP endpoint or registered clinical task; versioned draft lifecycle and provenance                                           | Scoped snapshot loading, validators, evaluation, and kill switch                                                        |
| EMRFire imports proprietary product code                   | Extraction-ready package layout, stable independent namespaces, and AST/dependency-boundary checks                                  | Independent build/release CI, SBOM, notices, and clean extraction test                                                  |
| White-labeling obscures security provenance or attribution | Visible brand is configuration; stable package/schema names and license files remain                                                | Administrative engine/version view, complete notices, and distribution test before release                              |
| License boundary infects proprietary code                  | Service-boundary ADR and version register                                                                                           | Exact-version legal review before production/distribution                                                               |
| Sensitive observability data                               | Minimal service health and correlation IDs                                                                                          | Collector allowlists and redaction tests before export                                                                  |
| Destructive recovery action                                | Persistent volumes and explicit runbooks                                                                                            | Encrypted backup and isolated restore drill                                                                             |

Threats must be revisited whenever intended use, jurisdiction, a provider, external integration, or
new data class is introduced.

## M00 authorization and composition threat extension

All controls below are **required design/validation work**, not implemented
mitigations. Approval owners, likelihood/severity and residual acceptance remain
open with the first workflow and jurisdiction. See `authorization-v1.md` for the
proposed contract and PLAN.md M01/M04/M07/M08 for implementation tasks.

| Threat / abuse case                                                       | Required control                                                                                                 | Required verification                                                                                     |
| ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| Private extension disables or bypasses policy                             | Core-owned repository/PEP, explicit approved backend, deny-all/fail-startup, no unrestricted ORM path            | Backend removal/error, admin/view/plugin/worker bypass and unknown obligation denial                      |
| Forged product tenant/principal binding crosses service boundary          | Authenticated audience-scoped workload plus server-verified EHR identity mapping; separate DB roles              | Wrong audience/credential/tenant, ambiguous mapping and identical-UUID non-entitlement tests              |
| Patient grant becomes access for every organization employee              | Intersect current membership, PractitionerRole, assignment, action ceiling, purpose and sensitivity              | Inactive/reassigned member, overly broad scope and mixed-result query tests                               |
| Consent or representative authority is abused                             | Versioned evidence, bounded grants/relationships, non-transitive delegation and reviewed jurisdiction exceptions | Forged/expired representative, conflicting/overdelegated grant and transition tests                       |
| Patient self-access reveals another person's protected data               | Verified subject/representative link and approved custodian/tenant policy; no global identity matching           | Cross-custodian and cross-tenant negative tests, exception review, export/transparency privacy            |
| Revoked authority survives tokens, caches or queued jobs                  | Read current authority; revision fencing; initially no permit cache; reauthorize each snapshot/proposal          | Revoke-after-enqueue, valid-token revoked-grant, policy/write race and delayed-event tests                |
| Query compiler leaks hidden rows/counts or accepts executable expressions | Typed allowlisted predicates before selection/count/pagination; no raw SQL/callbacks                             | Predicate injection, deny/empty plan, mixed results, history/include/reference non-disclosure             |
| Partial Consent/resource commit grants incorrect access                   | Atomically link canonical versions, projections, policy revision, audit and outbox                               | Fault injection at each stage, concurrent mutation/revocation, rebuild equality and rollback              |
| Emergency role becomes permanent unrestricted access                      | Eligible professional, named patient/purpose/reason, narrow expiry, protected review/notification                | Expiry/replay, bulk export/grant-management denial, audit failure and retrospective review                |
| Prompt/document attack obtains a broader snapshot or promotes a draft     | Minimum-necessary snapshot, approved input adapters, typed drafts, human review and EHR-side revalidation        | Malicious instructions/narrative, stale/duplicate/revoked proposal, provider egress and PHI-log tests     |
| Denial rolls back its audit or transparency leaks sensitive internals     | Protected independent denial audit and policy-aware patient disclosure projection                                | Failed clinical transaction retains denial evidence; tamper/retention and disclosure privacy tests        |
| Namespace/service split corrupts history or exposes private source        | Reviewed migrations, isolated credentials, standalone builds and source/history publication scans                | Fresh/forward schema and permission mapping, rollback/recovery, forbidden dependency and extraction tests |
| Newest dependency breaks security or FHIR semantics                       | ADR 0013 candidate matrix, evidence-based fallback, exact locks/digests and separate semantic gates              | Migration/round-trip/authorization regression and unsupported/security-risk downgrade rejection           |
