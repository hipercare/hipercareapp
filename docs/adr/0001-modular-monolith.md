# ADR 0001: Django modular monolith with isolated AI boundary

- Status: Superseded in part by ADR 0010
- Date: 2026-08-18

## Decision

Use Django and Django REST Framework as the authoritative **product-core** modular monolith. Keep
identity mappings, organizations, deployment capabilities, consent, AI-assistance provenance,
integrations, and audit as explicit Django applications in one transaction boundary. In Native
mode, Django also owns the required clinical data. In Connected mode, one external EHR owns the
  clinical chart behind a narrow repository adapter. This historical decision
  used a private FastAPI service for HiperHealth execution; ADR 0010 replaces
  it with a restricted non-HTTP Celery worker and makes the native R5 EMR the
  first implementation path.

## Consequences

- Authorization, tenant isolation, deployment context, consent, transactions, audit, jobs, and
  outbox data remain in the core API and PostgreSQL.
- The AI execution boundary receives scoped jobs and cannot mutate the chart directly.
- Additional service extraction requires evidence of independent scaling, security, or release
  needs.
- The current foundation exposes no patient or clinical endpoint because intended use and policy
  decisions remain open.
