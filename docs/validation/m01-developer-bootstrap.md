# M01 follow-up — explicit Docker-optional developer bootstrap

Date: 2026-09-17. **M01-T14 source/safety task: DONE. M01 overall: IN_PROGRESS.**
All shell commands used activated Conda `hipercare`. Docker was not invoked.
Existing uncommitted operator-retry work was preserved; no retained database,
real environment configuration, dependency version, lock or license was changed.

## Implemented source

- Private stdlib helper behind `scripts/bootstrap-dev.sh`, with isolated active
  Python startup. No arguments now produce a read-only prerequisite diagnosis.
- Explicit Python/web/all scopes, explicit lock resolution versus locked
  installation, and optional package-manager offline mode. Missing tools/locks
  stop before mutation; uv never targets the active Conda environment or an
  inherited environment destination. No tool/version fallback is invented.
- New-only, exclusively created mode-0600 ignored env configuration, no existing
  value reads/overwrites during preparation, path/link/ownership checks and
  source-compatible local-profile validation before any service action.
- Explicit Sugar development startup with local Unix context checks and no
  automatic database migrations or service-health claim. Inherited registry/
  configuration and Docker endpoint overrides are rejected for the corresponding
  actions rather than silently changing destinations. Other child overrides and
  ambient service/provider credentials are omitted, and routine output is sanitized.
- Updated README, runbook, PLAN and AGENTS. [ADR 0015](../adr/0015-explicit-developer-bootstrap.md)
  records assumptions, package boundaries, standards references and future options.

## Actual checks

| Check                                                        | Result                                        | What it establishes                                                                                                                                                              |
| ------------------------------------------------------------ | --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Focused bootstrap safety tests                               | **32 passed**                                 | Scope/version/lock preflight, frozen flags, fresh env permissions, preservation, invalid/secret input, path/link/override rejection, failure stopping and no implicit migrations |
| Entire script unit suite                                     | **74 passed**                                 | Existing private tooling controls plus the new bootstrap regressions                                                                                                             |
| Real shell-wrapper execution with newly created fake tools   | **Passed, included above**                    | Actual argument/environment orchestration with fake uv/pnpm; no package installation or Docker call                                                                              |
| Actual `--check`                                             | **Expected exit 2**                           | Python 3.14.6; Node 26.6.0 mismatches source `>=24.18 <25`; pnpm/uv unavailable on active PATH; both root locks absent                                                           |
| Actual `--check --scope python`                              | **Expected exit 2**                           | Python accepted, uv missing; no Node/pnpm or container probe                                                                                                                     |
| Actual `--install --scope python --offline`                  | **Expected exit 2 before installation**       | Missing uv stops mutation, without borrowing another Conda environment                                                                                                           |
| Ruff lint/format for new Python; shell syntax                | **Passed**                                    | Maintained source consistency, not installed-package/runtime acceptance                                                                                                          |
| Publication/candidate/import-boundary checks                 | **Passed**                                    | Private scripts stay outside all public candidates; publication remains disabled                                                                                                 |
| Four allowlisted extraction copies                           | **Verified and compiled**                     | No public candidate drift or private bootstrap dependency; no package build/install/publish                                                                                      |
| M00 evidence/status validation                               | **Consistent; deferred approvals still open** | No fabricated clinical/release approvals                                                                                                                                         |
| Changed/new Markdown and JSON formatting, `git diff --check` | **Passed**                                    | No unrelated existing formatting was rewritten                                                                                                                                   |

[Captured prerequisite output](m01-bootstrap-diagnostics.json) contains only
versions, fixed status messages and false acceptance flags. The diagnostic does
not record environment values, executable/home paths or service credentials.
The repository's real `env/development.env` was absent before and after these
checks; tests prepare files only in new disposable fixture directories.

The earlier E22 public-source extraction fingerprint remains
`03c1e51402fea380afbc20bee4adcb2495fd8127b9910f7b6d9a9de81d9b9562`
for its 205-file EHRFire backend profile. This private tooling change does not
invalidate that source snapshot or rewrite its historical test evidence. It does
not constitute new Django/PostgreSQL regression execution.

Executed commands included:

```sh
conda activate hipercare
scripts/bootstrap-dev.sh --check
scripts/bootstrap-dev.sh --check --scope python
scripts/bootstrap-dev.sh --install --scope python --offline
mkdir -p .cache
python -m unittest discover -s scripts/tests -p 'test_developer_bootstrap.py'
python -m unittest discover -s scripts/tests -p 'test_*.py'
sh -n scripts/bootstrap-dev.sh
python scripts/check-publication-candidates.py
python scripts/check-ehrfire-extraction.py
python scripts/check-open-source-boundaries.py
python scripts/validate-publication.py
python scripts/check-m00-readiness.py
git diff --check
```

Ruff 0.16.1 and the already cached Prettier CLI were used for formatting/lint
diagnostics from the activated shell; using Node 26 for formatting is not Node
24 application build/typecheck/browser acceptance. The unit runner used stdlib
`unittest` on Python 3.14.6, without importing alternate-version Django libraries.
Sugar's version-output parser was checked against the locally installed 1.19.2
source; no Sugar/Docker process or daemon was exercised for this change.

## Follow-up: installed uv platform suffix

A subsequent check in activated Conda `hipercare` found installed uv reporting
`uv 0.12.15 (x86_64-unknown-linux-gnu)`. The bootstrap version parser incorrectly
rejected the underscore in the platform suffix. It now accepts that metadata
while retaining stable-version checks and rejection of prerelease/multiline output.
Regression cases cover the observed output and a prerelease with the same suffix.

All **74 script tests** passed again, as did Ruff lint/format, shell syntax and
`git diff --check`. Actual `--check --scope python` now reports Python 3.14.6 and
uv 0.12.15 as **ok**; exit 2 remains expected solely because `uv.lock` is missing.
No dependency resolution, installation or Docker operation was attempted.
The earlier captured JSON and check table remain historical evidence, not the
current uv availability result. Version recognition is not dependency compatibility
or clean-install acceptance.

## Follow-up: installed-toolchain formatting cleanup

On 2026-09-17 the local prerequisite check passed with Python 3.14.6, uv 0.12.15,
Node 24.21.0, pnpm 11.22.0 and both root locks present. This supersedes the earlier
missing-tool observation, not the outstanding complete installation/runtime gates.

Prettier now formats the maintained files without rewriting exact-byte EHRFire
generator outputs. Seven explicit output paths were added alongside the existing
Pipeline DTO exclusion; their generator checks remain in `scripts/check.sh`.
The Observation precision fixture is separately excluded because formatting
removes intentional trailing decimal zeros. Its original bytes and lossless
projection assertion are preserved. The alternative of teaching backend
generators to invoke Prettier was rejected to avoid introducing a Node dependency
into reusable Python packages; broad JSON/fixture exclusions were also rejected.

- `pnpm format:check`: passed. Seventeen changed JSON files retained identical
  structure, strings and numeric lexemes. All eight canonical output files were
  byte-identical before/after formatting; the precision fixture is also unchanged.
- Script unit suite: **78 passed**; publication inventory, candidate coverage and
  import-boundary checks passed. Formatting public source changes its current
  extraction fingerprint, not the historical fingerprints in earlier evidence.
- EHRFire API/event/support-matrix and Pipeline DTO generator checks: **passed**.
  JSON contract and inactive n8n workflow validation: **passed**.
- Selected FHIR lossless/decimal tests: **3 passed**; converter CLI/configuration
  schema test: **1 passed**; EHRFire branding tests: **3 passed**.
- API-client Vitest suite: **6 passed, 1 failed**. The existing document-job test
  reuses one `Response` for multiple requests, causing an already-consumed-body
  error. The following Node pipeline checks did not run in that command.
- Full `scripts/check.sh` with `UV_LOCKED=1 UV_OFFLINE=1` passed formatting and
  stopped at ESLint configuration loading: the installed React Hooks plugin
  exposes `configs['flat/recommended']`, not `configs.flat.recommended`.
- The separately executed R5 diagnostic generator check still reports stale
  source/manifest. Both checked-in artifacts are unchanged from HEAD. Their
  recorded inputs are fhir.resources 8.2.0, fhir-core 1.1.5 and Pydantic 2.13.4;
  installed inputs are 8.3.0, 1.1.11 and 2.13.5 respectively. Regeneration requires
  a separate reviewed input/output comparison, not a formatting workaround.

All commands used activated Conda `hipercare`; targeted Python checks used the
installed workspace `.venv`, with no alternate-library injection. No dependency
pin, lock, deployment gate or database was changed. Docker was not invoked.
Lint configuration, API-client test isolation and R5 regeneration are subsequent
tasks; the full validation suite is **not passing** or claimed complete.

## Still open

- M01-T09: provision/evaluate the declared Node/pnpm/uv/runtime matrix, obtain
  genuine complete locks through approved resolution, then test clean installs
  and convert CI/images to frozen reviewed inputs. No network resolution was
  attempted; unavailable inputs are not version incompatibility evidence.
- M01-T13: exact-matrix/backend/frontend tests, independently installed wheels,
  actual Docker/Sugar startup, health, separate PostgreSQL credentials/roles,
  concurrency/recovery and live broker evidence. Source/fake-tool tests do not
  close these gates; Docker remains deliberately skipped.
- Bootstrap trusts installed tools, project/user configuration, dependency/build
  code and the worktree. Environment filtering and Unix-socket checks are not
  a hostile-code/filesystem sandbox, daemon identity proof or secret scan.
  Package-manager offline flags are not a network sandbox for arbitrary build hooks.
- No component publication, clinical/model activation, production identity or
  migration authority is granted by a passing bootstrap prerequisite check.
