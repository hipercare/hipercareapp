---
name: architecture
description: >
  Ownership boundaries and dependency rules for this codebase. Use when deciding
  where new code belongs, or when a change might cross a service boundary.
---

# Architecture

**Use when asked "where does X go?", when planning a feature that spans
packages, or before any change that might touch a boundary.**

## The two-backend rule (non-negotiable)

There are exactly two Django backends. They share **nothing** at the database
or ORM level.

| Backend      | Path                                                   | Database                 | Owns                                               |
| ------------ | ------------------------------------------------------ | ------------------------ | -------------------------------------------------- |
| **EHRFire**  | `projects/ehrfire/` + `services/ehrfire/`              | `EHRFIRE_DATABASE_URL`   | FHIR R5 clinical records, audit, access control    |
| **Pipeline** | `services/pipeline/api/` + `services/pipeline/worker/` | `HIPERCARE_DATABASE_URL` | Product state, jobs, pipelines, AI drafts, reviews |

**Pipeline may read EHRFire only via authenticated REST calls to
`/internal/v1/clinical-snapshots`.** It never imports `ehrfire_core` ORM
models. It never queries the EHRFire database directly.

The EHRFire composition (`services/ehrfire/settings.py`) raises
`ImproperlyConfigured` if `HIPERCARE_DATABASE_URL` is present. This is
intentional — it enforces the boundary at startup.

## Dependency direction

Dependencies flow in one direction only — from private/product code toward
public/reusable packages:

```
services/ehrfire  →  projects/ehrfire/apps/api  →  ehrfire-core  →  fhir-r5
extensions/ehrfire_access  →  ehrfire-core
services/pipeline  →  packages/pipeline-sdk  (no ehrfire ORM import)
apps/web  →  packages/api-client  →  packages/contracts
```

**Nothing in `projects/ehrfire/` may import from `services/`, `extensions/hipercare_access_policies/`, or any private HiPerCare package.**
Run `python scripts/check-open-source-boundaries.py` to verify.

## "Where does this new code go?" decision table

| New code is…                                  | Put it in                                                                      |
| --------------------------------------------- | ------------------------------------------------------------------------------ |
| A FHIR REST view (create/read/search/history) | `projects/ehrfire/apps/api/src/ehrfire_api/fhir.py`                            |
| A new FHIR resource type (database model)     | `projects/ehrfire/packages/ehrfire-core/src/ehrfire_core/fhir_store/models.py` |
| Authorization evaluation logic                | `extensions/ehrfire_access/src/ehrfire_access/backend.py`                      |
| A new EHRFire Django app installed privately  | `extensions/` or `services/ehrfire/`                                           |
| A Pipeline product feature (jobs, reviews)    | `services/pipeline/api/src/hipercare/`                                         |
| A Celery task (when approved)                 | `services/pipeline/worker/src/hipercare_ai_worker/tasks.py`                    |
| A frontend page component                     | `apps/web/src/prototype/*Pages.tsx`                                            |
| A shared TypeScript type (from OpenAPI)       | `packages/api-client/` (generated)                                             |
| The API contract definition                   | `packages/contracts/openapi/hipercare-core-v1.yaml`                            |
| A generic Django model generator utility      | `packages/pydantic-djmodel/` (no FHIR or private imports)                      |
| A generic HTTP/session safety middleware      | `projects/ehrfire/packages/security/`                                          |

## Package naming conventions

| Context                  | EHRFire (open)                                   | HiPerCare (private)           |
| ------------------------ | ------------------------------------------------ | ----------------------------- |
| Python import            | `ehrfire_api`, `ehrfire_core`, `ehrfire_fhir_r5` | `hipercare`, `hipercare_core` |
| Env vars                 | `EHRFIRE_` prefix                                | `HIPERCARE_` prefix           |
| Tenant header            | `X-EHRFIRE-Tenant-ID`                            | —                             |
| Legacy Django app labels | `emrfire_tenancy`, `emrfire_fhir_store`          | kept intentionally            |

**Do not rename `emrfire_tenancy` or `emrfire_fhir_store`.** These are
intentional retained-data identities (migration keys, SQL table names). The
naming is correct.

## What the edge (Caddy) routes

```
/api/*    →  Pipeline API  (services/pipeline/api)
/fhir/*   →  EHRFire API   (projects/ehrfire/apps/api)
/internal/* → DENIED       (never reachable from outside)
```

The `Caddyfile` lives at `infra/compose/caddy/Caddyfile`. Do not add new
top-level route prefixes without updating the Caddy config.

## Exit condition

The question "where does X go?" has a single clear answer, confirmed against
the ownership table and the boundary check. If genuinely ambiguous, write the
question to `.agents/PLAN.md` and ask the user.
