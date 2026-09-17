# M04 follow-up — audited operator retry

Date: 2026-09-16. Scope: source implementation of M04-T10's missing operator
retry evidence. **M04 remains IN_PROGRESS**: live transport, PostgreSQL and
deployment acceptance are not complete. All shell execution used activated
Conda `hipercare`; Docker was skipped. No retained database was migrated/reset,
transport enabled, deployment credential created or component published.

## Delivered

- Default-disabled exact `tenant-administrator/1.0.0` selection, fresh active
  user/tenant/admin membership checks and tenant-bound target lookup. No global
  staff/superuser bypass, clinical grant, public endpoint or shared demo identity.
- Explicit request UUID, bounded reason code and exact aware failure timestamp.
  Replays reauthorize and never reset a later episode. Changed actor/intent and
  stale/live/published events deny/conflict. The old event-only signature is gone.
- Atomic reset and protected immutable receipt, original actor snapshot,
  previous attempt/error/episode evidence and versioned local checksum. Exception
  content is not copied; clinical versions/audit and consumer receipts stay intact.
- Additive migrations `0009`/`0010`; PostgreSQL guards reject ordinary receipt
  mutation and unaudited dead-letter clearing. Read-only database-role/trigger
  acceptance inventory includes the new table and guards. PostgreSQL execution
  is still unverified, not inferred from SQL source or SQLite tests.
- Public package/command documentation and extraction allowlist; no private
  imports or license changes. [ADR 0014](../adr/0014-audited-outbox-operator-retry.md)
  records delegated assumptions, standards references and future alternatives.

## Actual validation

Diagnostics used Python **3.14.6**, Django **6.0.5**, Pydantic **2.13.4**,
`fhir.resources` **8.2.0**, pytest **9.0.3** and pytest-django **4.11.1** from
already cached local environments. This differs from declared Django `>=6.0.8`,
FHIR `8.3.0` and pytest `<9`; dependencies were not downgraded or re-pinned.
Unavailable tools/dependencies are not a compatibility finding.

| Check                                                               | Actual result                                       | Limits                                                                                      |
| ------------------------------------------------------------------- | --------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| New operator retry suite                                            | **38 passed, 2 skipped**                            | PostgreSQL trigger and concurrent-retry tests skipped on SQLite                             |
| Full EHRFire API suite in a new allowlisted public-only source copy | **187 passed, 14 skipped**                          | SQLite/cached libraries, not independently installed wheels or declared matrix              |
| Private EHRFire composition + access/policy tests                   | **30 passed, 1 skipped**                            | Diagnostic migration graph and policy tests, not PostgreSQL acceptance                      |
| Reusable security package                                           | **28 passed, 1 skipped**                            | Diagnostic session/HTTP controls                                                            |
| Pipeline API regression suite                                       | **87 passed, 2 skipped**                            | SQLite/eager diagnostics, not broker or production identity                                 |
| Private operations kit                                              | **52 passed**                                       | Local source/copy/inspection controls                                                       |
| Script unit tests                                                   | **42 passed**                                       | Static/fixture-based tool safety checks                                                     |
| Ruff lint and format checks for changed Python                      | **Passed**                                          | No runtime proof                                                                            |
| Public publication/candidate/import-boundary validators             | **Passed**                                          | All publication flags remain false                                                          |
| Four allowlisted extraction profiles                                | **Copy verification and Python compilation passed** | Fresh owned copies only; no install/build/publish                                           |
| Public API/event/support schema drift checks                        | **Passed**                                          | No endpoint or event-wire contract was changed                                              |
| EHRFire Django checks and migration drift                           | **No issues / no changes detected**                 | In-memory diagnostic configuration only                                                     |
| Fresh in-memory migration graph                                     | **Applied successfully**                            | Explicit `:memory:` assertion before migration; no retained database or PostgreSQL evidence |
| M00 readiness metadata                                              | **Consistent; approval gates still open**           | No reviewer approval fabricated                                                             |
| Changed/new Markdown/JSON formatting and `git diff --check`         | **Passed**                                          | Existing unrelated formatting was not rewritten                                             |

The primary suite rows (excluding the separately repeated focused retry suite)
contain **426 passing tests and 18 skips**. The earlier full-worktree API run was
183 passed/14 skipped before four final negative tests were added; the final
copied-source run includes all 187. Do not count repeated executions as additional
coverage. The source-copy manifest fingerprint and exact test output summary are
in [the extraction diagnostic](m04-operator-retry-extraction.json). That copy was
verified before tests and removed afterward; private workspace import paths were
excluded. Cached third-party library paths remained diagnostic inputs. Historical
M10 manifests describe their earlier source snapshot and were not rewritten.

Representative commands, with the applicable installed packages (or explicitly
identified cached diagnostic source paths):

```sh
conda activate hipercare
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml \
  projects/ehrfire/apps/api/tests/test_outbox_operator_retry.py -o addopts= -q
python -m pytest -p django -c projects/ehrfire/apps/api/pyproject.toml \
  projects/ehrfire/apps/api/tests -o addopts= -q
python -m unittest discover -s scripts/tests -p 'test_*.py'
python scripts/check-publication-candidates.py
python scripts/check-ehrfire-extraction.py
python scripts/check-open-source-boundaries.py
python scripts/validate-publication.py
python projects/ehrfire/scripts/generate-api-contracts.py --check
python projects/ehrfire/scripts/generate-event-schema.py --check
python projects/ehrfire/scripts/generate-support-matrix.py --check
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test \
  python projects/ehrfire/apps/api/manage.py makemigrations --check --dry-run
```

## Remaining gates and assumptions

The command assumes a protected administrative process asserts the local actor;
it does **not** authenticate the person at the terminal. Verified privileged
identity, dedicated operational policy if required, durable denial auditing,
independent signed/WORM checkpoints, runtime/migration-role separation,
PostgreSQL trigger/race acceptance and live transport supervision remain open.
Local checksums/guards do not sandbox trusted Python, raw SQL or table owners.
The retry policy and event transport both remain unselected by default.

Node 24/pnpm, declared dependency locks and clean installed-package acceptance
remain outstanding. Native PostgreSQL tools (`postgres`, `initdb`, `pg_ctl`,
`psql`) were not available on the activated environment's PATH; no database
daemon was started. Docker was deliberately not attempted. These gaps do not
justify enabling clinical data/model calls or claiming a completed milestone.
