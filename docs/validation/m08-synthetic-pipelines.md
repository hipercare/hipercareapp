# M08 — synthetic no-model Pipeline evidence

Date: 2026-09-16. Status: **IN_PROGRESS**, clinical/model activation blocked.
All execution used activated Conda `hipercare`. Docker was explicitly skipped.
No retained database was migrated/adopted/deleted; migrations were applied only
to disposable SQLite test/in-memory databases.

## Delivered source

- Independently packaged private `pipeline-sdk`: exact immutable definition,
  safety profile, input/output contracts, fixed no-I/O plugin and strict draft
  validation. No chart ORM, Django, provider, model or hidden reasoning.
- Private `hipercare.pipelines` application: definition versions, job-bound runs,
  restartable steps, immutable structured drafts/review decisions, blocked
  proposal intents, versioned identifier events and invalidation receipts.
- Additive `jobs.0002` delivery/lease/type migration and `pipelines.0001/0002`
  tables/constraints/PostgreSQL evidence guards. No existing app/table identity
  was renamed or historical chart data rewritten.
- Durable `JobDelivery` intent in the job transaction, bounded publish leases,
  acknowledgment at claim, single queued claims, task-type binding, stale-worker
  fencing, execution recovery and bounded manual retry. Operator command
  `reconcile_async_jobs`; no scheduler automatically enabled. Reviewed
  `--adopt-legacy` is required to record missing historical queued intents.
- Fresh local synthetic account/tenant/physician/run checks, coded edits,
  immutable idempotent review, CSRF, bounded/strict JSON and no-store responses.
  Review never mutates a chart; the promotion boundary always denies.
- Generated EHRFire client consumer helper resolves short-lived delegated
  context on each call and returns references/hashes/authority metadata only,
  discarding the Bundle. It is not a live transport or an input mode of the demo.
- React disconnected `/demo/pipeline` and separate authorized synthetic run
  review page/client. The latter uses generated Pipeline OpenAPI DTOs and exact
  retry keys, not an independent authorization policy.
- Python/Node tests, publication/import checks, CI selection and generated DTO
  freshness checks. PostgreSQL tests are configured for a separate disposable
  Pipeline test database when `HIPERCARE_TEST_DATABASE_URL` is supplied.

The [operational guide](../../services/pipeline/api/docs/synthetic-pipelines.md)
records API shapes, boundaries, limits, migration/reconciliation workflow and
what is deliberately not enabled. M08-T06's fixed no-model task is delivered;
other task-level acceptance/gates remain individually labeled in `PLAN.md`.

## Diagnostic results

| Executed check                                                                           | Result                                             |
| ---------------------------------------------------------------------------------------- | -------------------------------------------------- |
| Pipeline API/lifecycle/snapshot consumer tests                                           | 81 passed; 2 PostgreSQL tests skipped              |
| EHRFire API/core regression                                                              | 147 passed; 12 PostgreSQL cases skipped            |
| Access extension/private composition/policy regression                                   | 30 passed; 1 PostgreSQL case skipped               |
| Isolated Python EHRFire client                                                           | 15 passed                                          |
| R5 package                                                                               | 101 passed                                         |
| Generic build-time generator                                                             | 45 passed; 1 unavailable Hypothesis module skipped |
| Restricted HiperHealth worker                                                            | 5 passed                                           |
| Independent Pipeline SDK                                                                 | 3 passed                                           |
| Standard-library script suite (including DTO emitter)                                    | 35 passed                                          |
| Direct Node Pipeline simulation checks                                                   | 5 passed                                           |
| Direct Node synthetic review transport checks                                            | 3 passed                                           |
| Retained governance simulation/browser EHRFire client checks                             | 4 + 2 passed                                       |
| **Total diagnostic tests**                                                               | **476 passed; 16 skipped**                         |
| Ruff lint/format, maintained Python scope                                                | Passed; 319 Python files formatted                 |
| Django system check / migration drift                                                    | Passed; no changes detected                        |
| Complete Pipeline disposable SQLite migration graph                                      | Passed, including additive M08 migrations          |
| Pipeline OpenAPI regenerated/validated and compared; generated DTO freshness             | Passed                                             |
| EHRFire API/client/event/support and M03 diagnostic generation freshness                 | Passed                                             |
| Publication/import/extraction, M00 metadata, contracts/n8n validators                    | Passed                                             |
| Targeted cached Prettier (excluding existing AGENTS table layout) and `git diff --check` | Passed                                             |

Tests cover enqueue/review idempotency; explicit accept/edit/reject; no implicit
worker review; wrong tenant/account/role/task type; inactive requester, revoked
membership, invalidation after enqueue/step/draft; stale revision/conflicting
replay; strict properties/JSON/CSRF; fixed draft integrity; append-only evidence;
snapshot denial/context expiry/tenant/actor/delegation/hash/freshness; no retained
Bundle; callback loss, broker failure/backoff/exhaustion; duplicate claim;
partial-step and draft-commit restart; expired/stale dispatch completion;
cancellation; bounded historical adoption; and transaction rollback.

These are direct service calls, SQLite transactions and mocked/eager Celery/
transport failure injections, **not** live process-kill, RabbitMQ, EHRFire grant,
PostgreSQL concurrency or chart-promotion acceptance. The two new PostgreSQL
cases (raw evidence guard and concurrent claim/review replay) remain skipped
locally. Node checks run pure reducer/transport code, not React rendering.

A separate `AGENTS.md` Prettier check still warns on its pre-existing table
layout: comparison with `HEAD` has the same 62 formatting-diff lines. The new
M08 text introduces no additional formatting differences; unrelated tables were
left intact. A full repository formatting pass is not claimed.

## Actual environment and reproduction

The inherited diagnostic environment uses Python 3.14.6, Django 6.0.5,
fhir.resources 8.2.0, Pydantic 2.13.4, pytest 9.0.3 and cached drf-spectacular
0.28.0. Node is 26.6.0. This is **not** the declared Django >=6.0.8/FHIR 8.3.0,
pytest <9, Node 24/pnpm toolchain. No baseline was downgraded and no dependency
incompatibility was inferred from unavailable network/runtime. New SDK source
has no external dependencies; exact workspace locks remain absent.

Normal declared-toolchain commands (after a supported install) include:

```bash
conda activate hipercare
uv run pytest
uv run --package pipeline-sdk pytest -c packages/pipeline-sdk/pyproject.toml packages/pipeline-sdk/tests
uv run --package hipercare-ai-worker pytest -c services/pipeline/worker/pyproject.toml services/pipeline/worker/tests
uv run python scripts/generate-pipeline-client.py --check
scripts/check-openapi.sh
pnpm --filter @hipercare/api-client test
pnpm --filter @hipercare/web test
```

Actual diagnostics used the existing ignored `.cache/m01-diagnostic-env.sh`
PYTHONPATH overlay after Conda activation, adding the SDK/client source paths.
The cached drf-spectacular directory was appended to `sys.path` **after** stdlib
paths, not prepended (it contains obsolete stdlib-shadowing packages). Pytest's
Django plugin was explicitly loaded with plugin autoload disabled. These are
local diagnostic workarounds, not a supported install or a lockfile.

## Still open / explicitly not performed

- Approved clinical workflow/intended use, real clinician identity, M07 clinical
  authority/Consent and reviewer gates; clinical/provider PHI and model calls.
- Actual snapshot resolver/workload identity/transport and pipeline snapshot
  input mode; approved retained-data encryption/retention. No clinical Bundle
  is stored in Pipeline.
- Real EHRFire `ProposedClinicalUpdate` submission, current-input/version checks,
  resource mapping, FHIR/profile/terminology validation and chart promotion.
  Blocked intents/review tests are not a successful review/promotion vertical slice.
- Authenticated two-service subscriptions, dependency mapping, Consent/event
  invalidation transport, official Provenance and durable denied-access audit.
- PostgreSQL trigger/role/concurrency evidence, genuine API/worker/broker restart,
  poison/backlog monitoring, dispatch scheduling and recovery/restore acceptance.
  ORM guards/hashes do not resist raw SQL by owners or untrusted Python.
- Exact dependencies/locks, supported standalone build/install, Node 24/pnpm,
  TypeScript/ESLint, full Vitest/React/browser accessibility/E2E/human-factors tests.
  Two additional Vitest client test cases are maintained but **not run** here.
- Every Docker/image/Compose/service health check, intentionally skipped. The
  Pipeline image's SDK copy/install change has not been built or verified.

No clinical approval, publication or milestone completion is inferred from
these diagnostics. Source/API review mechanics are implemented; §19.2's actual
clinical/model-backed checkpoint is still open.
