# M09 — synthetic MVP hardening evidence

Date: 2026-09-16. Status: **IN_PROGRESS**; production exit is not met.
All shell execution used activated Conda `hipercare`. Docker was explicitly
skipped. No retained database was migrated, adopted, restored or deleted; only
disposable SQLite test/in-memory databases received migrations.

## Delivered source and boundaries

- Independently reusable Apache-2.0 `ehrfire-security`, consumed by both Django
  compositions without chart/private dependencies. Separate service IDs, cookie
  names, keys and databases remain required. Additive migrations create session
  fences and append-only termination evidence; PostgreSQL guard SQL is maintained
  but not runtime-verified locally. DB owners can bypass ordinary ORM/trigger
  safeguards; no tamper-proof or least-privilege deployment claim follows.
- Absolute 15-minute default sessions with browser-session cookies, generation
  checks on later authenticated requests and trusted operator termination.
  Pre-upgrade sessions require reauthentication. No public termination endpoint,
  bearer/workload revocation or OIDC/workforce identity is introduced.
- Bounded request body/target and account-or-peer rate counters, no-store/
  no-referrer/nosniff responses, safe framework HTTP logging, and composition-owned
  deployment check hooks. EHRFire emits OperationOutcome; Pipeline uses generic
  JSON. Updated generated OpenAPI contracts document infrastructure failures.
  LocMem is process-local, not distributed protection; ASGI/proxy body spooling,
  actual TLS, shared-cache trust, connection limits and identity remain open.
- Tenant-locked pending-job admission for new jobs and manual retries, atomic
  denial and idempotent replay. Private `job_operations_snapshot` emits only
  fixed-label aggregate lifecycle/delivery metrics, with no broker/SLO claim.
  M08 reconciliation still requires an explicit operator schedule.
- Private stdlib-only `operations-kit` source-readiness inventory and complete
  synthetic recovery inventory comparison. Bounded strict JSON and safe artifact
  paths reject malformed/partial/corrupt evidence. It does not execute backup,
  restore, decryption, migration, deployment, scans or publication. A matching
  recorded barrier/hash cannot prove actual quiescence or restore correctness.
- Bounded synthetic capacity probe, safety tests, CI/extraction/package wiring
  and the [operations runbook](../runbooks/mvp-operations.md). Docker copy/install
  changes are source-only; no images were built.

Optional resource/search/Bundle/import/export/prescribing expansion is deliberately
deferred until a client/use case is selected. No clinical workflow, real patient
data, new jurisdiction policy, model/provider call or chart promotion is enabled.

## Executed diagnostic results

| Executed check                                                        | Result                                             |
| --------------------------------------------------------------------- | -------------------------------------------------- |
| Independent HTTP/session security package                             | 28 passed; 1 PostgreSQL case skipped               |
| Independent offline operations kit                                    | 16 passed                                          |
| Pipeline API/lifecycle/client regression                              | 87 passed; 2 PostgreSQL cases skipped              |
| EHRFire API/core regression                                           | 149 passed; 12 PostgreSQL cases skipped            |
| Access extension/private compositions/policies                        | 30 passed; 1 PostgreSQL case skipped               |
| Independent Python EHRFire client                                     | 15 passed                                          |
| R5 package                                                            | 101 passed                                         |
| Generic build-time generator                                          | 45 passed; 1 unavailable Hypothesis module skipped |
| Restricted HiperHealth worker / independent Pipeline SDK              | 5 + 3 passed                                       |
| Standard-library scripts, including capacity refusal tests            | 38 passed                                          |
| Direct Node Pipeline / governance / review transport / EHRFire client | 5 + 4 + 3 + 2 passed                               |
| **Total diagnostic tests**                                            | **531 passed; 17 skipped**                         |
| Ruff lint / format, maintained Python scope                           | Passed; 350 files formatted                        |
| Both Django system checks / migration drift                           | Passed; no changes detected                        |
| Both complete disposable SQLite migration graphs                      | Passed, including new security migrations          |
| Pipeline OpenAPI generation/validation and generated DTO freshness    | Passed                                             |
| EHRFire API/client/event/support and diagnostic projection freshness  | Passed                                             |
| Publication/import/extraction, M00 metadata, contracts/n8n validators | Passed                                             |

New tests include declared and actual body limits, target bounds, forged tenant/
forwarding-header rate bypass, account buckets across peers, shared-cache failure,
hashed keys, service separation, missing/foreign/future/expired/stale-generation
sessions, browser-cookie lifetime, DB failure, immutable termination evidence,
safe framework records, Redis TLS option bypass and safe composition check errors.
Both service-level suites exercise session/capacity errors without granting chart
access. Pipeline tests cover rollback of rejected creation/manual retry, replay,
tenant separation and payload-free aggregate reports. Offline tests cover malformed
inventories, barrier/hash drift, actual corrupt bytes, missing/extra components,
unsafe paths, bounded JSON and sanitized CLI failure. Capacity safety tests deny
inherited service coordinates/secrets before migration or broker use.

Targeted cached Prettier and `git diff --check` pass. `AGENTS.md` retains its
pre-existing formatting differences (74 diff lines both in `HEAD` and the current
worktree); the new M09 text adds none. Unrelated tables were left intact, and a
full repository formatting/toolchain pass is not claimed.

These are SQLite/direct calls and mocked/eager transport diagnostics, not live
service, PostgreSQL-lock/trigger, RabbitMQ or independent security acceptance.
The Node checks exercise pure reducers/transport, not rendered React/browser E2E.

## Measured diagnostic capacity and source inventory

The checked-in [capacity report](m09-capacity.json) records **20 sequential
samples**, Python 3.14.6/Django 6.0.5, SQLite `:memory:`, mocked/eager Celery and
the exact script hash. Synthetic run/execution/reject-review timing was median
**82.930 ms**, p95 **154.446 ms**, maximum **203.830 ms**. The 2 KiB body-guard
microbenchmark was median **0.096 ms**, p95 **0.305 ms**, maximum **3.118 ms**.
It excludes session/database authorization, distributed rate counting and live
network effects. These observations are neither targets nor production SLOs;
clinical search/snapshot throughput and denial-of-service capacity are untested.

The [source-readiness report](m09-source-readiness.json) records local distribution
metadata hashes, missing locks and non-digest-pinned base images. All twelve
release control groups remain `not-verified`; readiness exits **2** deliberately.
No resolved SBOM, vulnerability/license scan, signature, dependency upgrade review
or reviewer approval is inferred from the inventory. Recovery tests compare
invented inventory artifacts, not encrypted backups or restored databases.

## Environment and reproduction

The available diagnostic overlay uses Python 3.14.6, Django 6.0.5,
fhir.resources 8.2.0, Pydantic 2.13.4, pytest 9.0.3 and cached drf-spectacular
0.28.0. Node is 26.6.0; pnpm and Hypothesis remain unavailable. This is **not**
the declared Django >=6.0.8/FHIR 8.3.0, pytest <9, Node 24/pnpm matrix. No version
was downgraded and unavailable registry/runtime is not an incompatibility finding.
Exact workspace locks and clean supported installs remain unresolved.

Normal commands after an approved supported installation:

```bash
conda activate hipercare
uv run --package ehrfire-security pytest -c projects/ehrfire/packages/security/pyproject.toml projects/ehrfire/packages/security/tests
uv run --package hipercare-operations-kit pytest -c packages/operations-kit/pyproject.toml packages/operations-kit/tests
uv run pytest
uv run --package ehrfire-api pytest -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests
uv run --package hipercare-core python scripts/measure-synthetic-capacity.py --samples 20
uv run --package hipercare-operations-kit python -m operations_kit readiness --root .
# The readiness command intentionally exits 2, not a release pass.
scripts/check-openapi.sh
uv run python scripts/generate-pipeline-client.py --check
```

Actual diagnostics sourced ignored `.cache/m01-diagnostic-env.sh` after Conda
activation, adding security/operations-kit/SDK/client source directories to
`PYTHONPATH`. The cached drf-spectacular site directory was appended to `sys.path`
after stdlib paths; pytest's Django plugin was loaded explicitly. Cached Ruff
and direct Node execution are diagnostics, not a supported installation.

## Remaining acceptance gates

- Exact locks/toolchain, clean standalone wheel installation and full frontend
  TypeScript/ESLint/Vitest/rendered-browser/accessibility/human-factors acceptance.
- Actual PostgreSQL trigger/concurrency/least-privilege evidence, independent
  service keys/roles/networks, OIDC/PKCE/workload authentication, verified TLS,
  shared counters, encryption/KMS/rotation and injected secret lifecycle.
- Real broker topology/TLS/ACL/dead-letter/poison/failure/recovery/concurrency,
  process restart, safe reconciliation scheduling and measured clinical load/SLOs.
- Encrypted cross-service backup/restore, complete logical inventory collectors,
  actual writer barriers, object reconciliation, retention/holds, approved
  RPO/RTO and operator migration/rollback rehearsal. No retained data was touched.
- Dependency/image/license scans, resolved SBOMs, signatures/digest-pinned builds,
  independent security/hazard review and official FHIR conformance.
- Selected clinical workflow/jurisdiction/rights policy, incident/training/support
  reviewers and accountable release decisions. These are deferred production
  choices, not required to continue generic synthetic demonstration engineering.
- Every Docker/image/Compose/service-health check was explicitly skipped.

M09 task labels and E20 in `PLAN.md` preserve those distinctions. No production,
clinical, publication or full-milestone approval follows from these diagnostics.
