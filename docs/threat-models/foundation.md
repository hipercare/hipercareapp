# Foundation threat model

Status: initial engineering threat model; clinical and regulatory review required.

## Assets

- tenant membership and identity mappings;
- patient and clinical records;
- consent, provenance, and append-only audit events;
- documents, images, backups, credentials, and encryption keys;
- AI inputs, evidence, drafts, evaluation results, and model budget.

## Trust boundaries

```mermaid
flowchart LR
  Client[Web or native client] --> Edge[TLS edge]
  Edge --> Core[Django core API]
  Core --> Repo[Native repository or external EHR adapter]
  Core --> Data[(HiPerCare PostgreSQL and object storage)]
  Core --> Jobs[Authoritative AsyncJob]
  Jobs --> Rabbit[Private RabbitMQ delivery]
  Rabbit --> Worker[Private Celery worker]
  Worker --> AI[Private AI service with HiperHealth]
  Core --> Outbox[External integration outbox]
  Outbox --> N8N[Private n8n]
  AI -->|Short-lived minimum-data grant| Core
  AI --> Provider[Approved model provider]
  N8N --> External[Approved integrations]
```

The public-to-edge, user-to-tenant, core-to-worker, worker-to-provider, environment, and
backup/restore boundaries each require separate authentication and authorization.

## Initial threats and controls

| Threat | Foundation control | Required follow-up |
| --- | --- | --- |
| Broken object authorization | Default-authenticated API; no patient endpoints | Policy engine and cross-tenant tests before patient APIs |
| Session or token theft | Same-site sessions; no browser token storage | Select OIDC provider, MFA, revocation, mobile secure storage |
| Tenant data leakage | Organization-scoped domain keys | Mandatory query scoping and PostgreSQL RLS evaluation |
| Competing clinical truth | Exactly one active repository configuration; unknown adapters fail closed; OpenEMR source-version/reconciliation checks | Authenticated transport and wider adapter conformance before Connected use |
| Capability escalation | Active persisted allowlist intersected with role policy | Purpose, relationship, consent, property, and state policies before clinical APIs |
| Audit tampering | Append-only application model | Separate retention store and database-role restrictions |
| Prompt injection/exfiltration | Structured contract, approved-use-case gate, no model calls | Retrieval isolation, egress allowlists, injection evaluation |
| n8n becoming a PHI store | Opaque versioned job envelope, private networks, execution-data retention disabled, unsafe nodes excluded | Signed callback ingress and workflow-specific minimum-data review |
| RabbitMQ or Flower becoming a PHI store | Identifier-only Celery messages, JSON-only serializer, no result backend, no public ports, nonpersistent development-only Flower | Broker inspection test, retention/queue policy, encrypted transport, access review, and production diagnostics decision |
| Duplicate or stale task mutates the wrong job | Tenant/correlation/dispatch validation, database locks, idempotent synthetic output, late acknowledgement, cooperative cancellation | Crash/redelivery/load tests, stage-level idempotency for every external side effect |
| Database commit succeeds but task is not published | Post-commit publisher confirms and sanitized publish failure state | Transactional outbox/reconciliation and stuck-job alert before production |
| Forged or replayed workflow callback | No callback endpoint; receipt uniqueness and locked state transitions | Workload authentication, signature, timestamp/replay window, and rate-limit tests before ingress |
| Wrong country policy selected | Exact `us`/`bo` foundation pack pin; unknown/unversioned configurations yield no capabilities | Reviewed versioned legal, consent, retention, terminology, and clinical pack content |
| HiperHealth or model mutates chart | No execution endpoint; versioned draft lifecycle and provenance | Scoped snapshot grants, validators, evaluation, and kill switch |
| License boundary infects proprietary code | Service-boundary ADR and version register | Exact-version legal review before production/distribution |
| Sensitive observability data | Minimal service health and correlation IDs | Collector allowlists and redaction tests before export |
| Destructive recovery action | Persistent volumes and explicit runbooks | Encrypted backup and isolated restore drill |

Threats must be revisited whenever intended use, jurisdiction, a provider, external integration, or
new data class is introduced.
