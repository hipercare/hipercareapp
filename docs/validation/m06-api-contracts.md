# M06 — bounded API, snapshot and client contracts

Date: 2026-09-16. **Milestone remains IN_PROGRESS.** This delivers synthetic
engineering source; official, runtime and clinical acceptance are not complete.

## Source delivered (M06-T01–T08)

- Retained `/fhir/R5`, non-redirecting slash aliases, accurate bounded metadata
  and stable engine provenance; response-only server metadata and stale ETag 412.
- Body-only POST search, context-bound expiring cursor/history bounds, sanitized
  errors/logging, explicit media handling, request limits and no-store responses.
- Default-disabled batch/transaction experiment with ordinary per-entry policy,
  final group authority/terminology rechecks, atomic rollback, bounded create URNs,
  create-receipt replay and independent batch outcomes. Unsupported operations and
  cyclic/dependent shapes fail closed. No overall Bundle receipt exists.
- Default-denied private snapshot adapter/core service with workload/delegated
  user context, explicit patient/encounter/category/version selection, hashes and
  decision/authority evidence. Browser edge configuration denies `/internal/*`.
  No verifier/provider is shipped, chart copy is persisted or workflow activated.
- API-owned versioned OpenAPI plus generated Python/TypeScript DTOs and packaged
  validators. Grant/transparency-query/amendment/proposal shapes are design-only.
- Apache-2.0 Django-free Python client, separate browser client, Pipeline and web
  consumer contract tests, publication/import/extraction guards and CI checks.
  Dockerfile source includes the client for its consumers; no image was built.

The extraction-local [API guide](../../projects/ehrfire/docs/api-contracts.md)
documents exact implemented limits and explicitly unsupported semantics.

## Executed local diagnostics

All shell commands activated Conda **hipercare**. Python was **3.14.6**. As in
M01–M05, the ignored diagnostic helper used cached libraries rather than a resolved
workspace installation: Django **6.0.5**, FHIR **8.2.0**, Pydantic **2.13.4** and
pytest **9.0.3**. Requirements still include Django **>=6.0.8,<6.1**, FHIR **8.3.0**
and pytest **<9**. No pins were downgraded, new release selected or dependency
acquisition attempted. Local Node was **26.6.0**, not the required Node 24 baseline.

Results:

| Diagnostic                       | Result                     | Important limit                                             |
| -------------------------------- | -------------------------- | ----------------------------------------------------------- |
| EHR API/core suite               | **142 passed, 12 skipped** | Disposable SQLite; PostgreSQL cases explicitly skipped      |
| Independent Python client        | **15 passed**              | Injected synthetic transport, no network/credentials        |
| R5 package                       | **101 passed**             | Cached 8.2.0 models, not official validator acceptance      |
| Generic compiler                 | **45 passed, 1 skipped**   | Hypothesis unavailable                                      |
| Private composition/extensions   | **4 passed**               | Deny-only/test configuration                                |
| Pipeline API                     | **28 passed**              | Includes two new consumer tests; cached-library diagnostics |
| Restricted worker                | **5 passed**               | No clinical/model execution                                 |
| Script standard-library suite    | **32 passed**              | Inventory/metadata/guard checks, not human approvals        |
| Browser client direct Node tests | **2 passed**               | Plain Node 26, mocked fetch; not pnpm/Node 24 acceptance    |

Coverage includes server metadata without source/hash rewriting, duplicate/invalid
JSON and byte bounds, media/version rejection, POST search and cursor binding,
fresh authority, bounded history, unsupported operations and default denial.
Bundle tests cover forward references/replay/stale preconditions, rollback after
late revocation or a tombstone read, per-entry batch failures, membership ceilings,
object/cross-tenant denial and session CSRF. Snapshot tests cover exact minimal
selection/version/hash, missing/expired/scoped/tenant/patient/encounter context,
unsupported property obligations, forged identity fields, cookies, absent credentials,
authority loss before commit and real API response validation by the public client.

Validation commands after diagnostic environment setup (not installation instructions):

```bash
export PYTHONPATH="$PWD/projects/ehrfire/packages/client/src:$PYTHONPATH"
export TMPDIR="$PWD/.cache"
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests -q
python -m pytest -c projects/ehrfire/packages/client/pyproject.toml projects/ehrfire/packages/client/tests -q
python -m pytest -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests -q
python -m pytest -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests -q
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml services/ehrfire/tests extensions/ehrfire_access/tests extensions/hipercare_access_policies/tests -q
python -m pytest -c services/pipeline/worker/pyproject.toml services/pipeline/worker/tests -q
python -m unittest discover -s scripts/tests -p 'test_*.py'
node packages/ehrfire-client/tests/client.test.mjs
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test python -m django check
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test python -m django makemigrations --check --dry-run
python projects/ehrfire/scripts/generate-api-contracts.py --check
python projects/ehrfire/scripts/generate-event-schema.py --check
python projects/ehrfire/scripts/generate-support-matrix.py --check
python projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check
python scripts/check-open-source-boundaries.py
python scripts/check-ehrfire-extraction.py
python scripts/validate-publication.py
python scripts/check-m00-readiness.py
python scripts/validate-contracts.py
python scripts/validate-n8n-workflows.py
python scripts/validate-fhir-package-lock.py
git diff --check
```

The first Pipeline attempt could not import `drf_spectacular`; adding its entire
old environment to PYTHONPATH also shadowed standard-library asyncio and was
discarded. The successful diagnostic appended that cached site-packages path
**after** standard-library/current import paths via a `runpy` launcher and invoked
`pytest -p django -c pyproject.toml services/pipeline/api/tests -q`. This is not a
supported install or evidence that the declared dependency matrix is satisfied.
That cached drf-spectacular was **0.28.0**. Pipeline system and migration-drift
checks passed, and regenerated Pipeline OpenAPI was byte-identical to the
maintained contract; no unrelated Pipeline contract/client was rewritten.

API schema/client/event/support/generated-source freshness, JSON Schema component
syntax, extraction/import/publication checks, contract/n8n/FHIR metadata checks and
M00 evidence consistency passed. FHIR archive integrity is still unresolved;
M00 metadata still reports intentionally deferred approvals. Local Ruff and
targeted cached Prettier checks passed. M03 generated artifacts and event v1 are
unchanged. No new database migration is introduced.

## Open acceptance and non-claims

1. **Exact dependencies and builds:** uv/pnpm locks, declared Python matrix,
   independent wheel installs and Node 24/pnpm lint/typecheck/build remain open.
   The two web-app Vitest consumer tests are maintained but were not run locally;
   mocked browser-package tests do not establish frontend acceptance. No full
   `scripts/check.sh` success or remote CI result is claimed.
2. **Runtime:** Docker was explicitly skipped. No PostgreSQL/Caddy/service health,
   transaction concurrency/commit-guard/recovery, broker or container build ran.
   Twelve PostgreSQL skips are not successes. No retained data was migrated,
   rewritten or deleted; only disposable test databases applied existing migrations.
3. **FHIR:** no official archive/validator/profile fixtures or full FHIR paging,
   conditional/cyclic transactions or signed-content semantics were accepted.
   Local `fhir.resources` structure checks and OpenAPI freshness are not conformance.
4. **Identity and clinical policy:** workload identity/delegation verifier, actual
   grants/Consent, patient identity, clinical category/property rules and real
   minimum-necessary approval remain M07/client work. The only purpose is
   `synthetic-demo`; shipped authorization denies access. DTOs do not grant authority.
5. **Integration:** no live Pipeline snapshot transport, UI clinical feature,
   proposal/promotion API, queued clinical workflow, model call or public release
   was enabled. Bundle source remains off by default. Edge configuration and
   logging filters require deployment-level verification; external logs are not
   controlled merely by application source.
