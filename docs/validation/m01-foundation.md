# M01 foundation implementation evidence — 2026-09-14

M00 has no remaining in-scope MVP engineering tasks. T04–T08 remain explicitly
deferred clinical/release approvals. **M01 is not complete:** the source changes
below exist, but reproducible installs and full runtime acceptance are blocked.
No patient data, provider/model execution, production deployment or publication
was enabled. Existing modified/untracked work was preserved and moved in place;
no Git commit, volume deletion or retained-data migration was performed.

## Implemented source

- Backend-only `projects/ehrfire` core, R5 and REST/reference distributions;
  upstream frontend moved to `apps/ehrfire-web` with original LICENSE/NOTICE.
- Private `services/ehrfire`, `services/pipeline/api`, `services/pipeline/worker`,
  intended-public `extensions/ehrfire_access` and private policy extension.
  New access code has no release license approval and is not yet Apache-licensed.
- Core authorization v1 DTO/protocol, settings loader, default-deny extension,
  mandatory repository context/action/tenant/membership ceiling, constrained
  search-before-limit, freshness recheck and transaction-bound access audit.
  Unknown decisions, restrictions, obligations, versions and backend errors deny.
  The only permit backend is test source, excluded by wheel package selection and
  the multi-stage EHR runtime-image definition (archive/image builds still unverified).
- Every HTTP clinical path uses the repository. CI rejects direct chart-model
  imports from API/extension consumers and all EHR imports in Pipeline. This is
  a trusted-code architecture boundary, **not** a sandbox for arbitrary Python,
  hostile plugins or raw SQL. Full policy, DB-role tamper resistance, references,
  revocation races and obligation handlers remain M04/M07 work.
- Original Django app labels, table/constraint/index names and migration keys
  stay `emrfire_tenancy` / `emrfire_fhir_store`. Pipeline's `hipercare` and
  `hipercare_core` imports/migrations and versioned product contracts stay stable.
  FHIR REST uses `X-EHRFIRE-Tenant-ID`; the old prototype header is not aliased.
- Inherited nested-enum lookups prevented model import. They now use the same
  literal constraint values. An additive `0002_optional_json_fields` migration
  permits empty profile lists and null deletion payloads in Django validation;
  content constraints/clean validation remain. No historical SQL names changed.
- Five Compose/Sugar profiles include two isolated PostgreSQL clusters, separate
  non-superuser application owners, credentials and session keys/cookie names.
  The restricted worker has only its own broker network, user/vhost and `ai`
  queue; it has no API listener, database network or default provider egress.
- The existing Caddy edge routes `/api/*` to Pipeline and `/fhir/*` to EHRFire;
  it is not a BFF, identity provider, authorization engine or persistence layer.
- Component inventory/schema/validator and negative tests; automatic registry
  push/sign/mirror steps removed. Build workflow creates validation images only.
- Disposable integration/restore harness creates a random fresh project, rejects
  existing resources, fixed container names, external/retained volumes and
  writable host mounts, does not overwrite operator image tags, and does not inherit application secrets
  from the shell.
  Its explicit `--disposable` option authorizes cleanup only of its own new data.
- Isolated public-wheel build/test CI is defined. It does not establish a passing
  wheel build or independently resolved deployment yet.

## Checks actually executed

| Check                                                          | Result                                               | What it establishes                                                                                                                      |
| -------------------------------------------------------------- | ---------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Standard-library `scripts/tests/test_*.py`                     | 29 passed                                            | M00 reporting, publication restrictions, package inventory, namespace identities, unsafe cleanup and chart-import bypass regressions     |
| Publication, import-boundary and clean-copy extraction scripts | Passed                                               | Source/metadata/syntax boundaries, not wheel install or malicious-plugin isolation                                                       |
| FHIR lock metadata check                                       | Passed with unresolved integrity explicitly reported | Not official artifact integrity or FHIR conformance                                                                                      |
| `scripts/compose-config.sh`                                    | All five example environments render                 | Not Docker/Caddy/broker runtime                                                                                                          |
| `scripts/check-compose-isolation.py`                           | All five overlays pass                               | Network/credential/DB/user/session/broker/routing structure using synthetic config                                                       |
| Local Ruff 0.16.1, Python source lint/format                   | Passed                                               | Static checks, not declared dependency resolution                                                                                        |
| EHRFire API/authorization/upgrade diagnostic suite             | 28 passed, 2 skipped                                 | SQLite functional regression evidence; PostgreSQL concurrency tests skipped                                                              |
| Extension/private-composition diagnostic suite                 | 4 passed                                             | Deny-only extension and isolated settings/migration graph; not independent wheel installation                                            |
| R5 registry diagnostic suite                                   | 4 passed                                             | Existing bounded synthetic validation/search tests, not pinned/official conformance                                                      |
| Pipeline API diagnostic suite                                  | 26 passed                                            | Product/capability/job/API regressions; a separate process from the restricted worker                                                    |
| Pipeline worker diagnostic suite                               | 5 passed                                             | Disabled clinical execution, identifier envelopes and fake HiperHealth wrapper; no provider calls                                        |
| Pipeline OpenAPI diagnostic generation                         | Validated and updated                                | Only the renamed session cookie security scheme changed; JSON request/response types unchanged, TS regeneration not run                  |
| Generator diagnostic suite                                     | 7 passed                                             | Deterministic source and manifest regression tests; corrected a stale assertion to include the already-generated explicit `default=None` |
| Reference and Pipeline `makemigrations --check --dry-run`      | No changes detected                                  | Diagnostic model/migration-state parity only                                                                                             |

**Diagnostic environment limitation:** Python 3.14.6 used already-installed local
libraries via a temporary, ignored import path: Django **6.0.5**, DRF **3.16.1**,
Pydantic **2.13.4**, `fhir.resources` **8.2.0**, Celery **5.6.3**,
`drf-spectacular` **0.28.0** and pytest **9.0.3**. API and worker suites now run in
separate processes to prevent Celery shared-task registration contaminating the
restricted worker test app. This is deliberately **not** the
declared Django `>=6.0.8,<6.1` / FHIR **8.3.0** acceptance matrix, an installed
workspace, a lockfile, or approval to downgrade. Dependency metadata was not
changed to match the available host libraries. Repeat every runtime check using
resolved declared dependencies before closing M01.

## Remaining blockers and acceptance work

1. Public package registry DNS fails (`Temporary failure in name resolution`).
   An installed uv 0.10.10 was located outside PATH; an offline lock attempt with
   a workspace-local cache failed because exact FHIR 8.3.0 is not cached. Neither
   `uv.lock` nor `pnpm-lock.yaml` was fabricated. Provision Node 24/pnpm 11.22,
   the approved tools/dependencies, resolve locks and switch installs to frozen.
2. Host Node is 26.6.0, not Node 24; pnpm is absent. Frontend format/lint/typecheck,
   tests and builds did not run. `scripts/check.sh` cannot complete there.
3. Pipeline/worker tests and OpenAPI generation passed only in the diagnostic
   environment above. Repeat them with the declared locked matrix; generated
   client/type/build verification remains blocked by Node/pnpm.
4. Docker CLI 27.5.0 is present, but access to `/var/run/docker.sock` is denied.
   No container was started/built; no PostgreSQL concurrency, broker bootstrap,
   wrong-service connection, Caddy routing, health or restore runtime test passed.
5. The isolated wheel script was attempted offline and stopped at missing cached
   `hatchling`; no wheel was built. Run the isolated wheel script, both real database migration graphs, negative
   credential/network checks, integration and restore drills on **new disposable
   data**. Retained databases need the separate operator cutover procedure.
6. Generated FHIR projections do not exist yet (M02/M03); CI cannot validate
   nonexistent generated drift. Production OIDC/PKCE, advanced clinical access
   policies, public release decisions and clinical launch remain separate gates.
