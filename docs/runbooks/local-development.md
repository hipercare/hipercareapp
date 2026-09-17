# Local development runbook

Use synthetic data only. This is a non-production MVP; no bootstrap command
approves clinical/model execution, a deployment, a license change or publication.
Activate Conda `hipercare` before local commands in this environment.

## 1. Diagnose without Docker or mutations

```sh
conda activate hipercare
scripts/bootstrap-dev.sh                 # Same as --check.
scripts/bootstrap-dev.sh --check --scope python
scripts/bootstrap-dev.sh --check --scope web
```

The default prints JSON with actual installed tool versions and lock presence.
Exit **2** means missing/mismatched tools, missing/unsafe locks or invalid source
metadata. Exit **0** means only that these shallow prerequisite checks passed;
`present-unverified` locks are not proof of resolution, installation, service
health, conformance or release. No env file, package install, automatic tool
provisioning, database connection or Docker/Sugar probe is requested. Bounded
version probes execute trusted binaries; this is not a hostile-tool sandbox.

Python-only work needs the source-declared Python baseline and uv `>=0.8.22`,
not Node/pnpm. Web work checks `package.json` Node engines and exact pnpm version,
not Django. Container prerequisites are checked only with explicit
`--check --containers` or `--start`; **skip these while Docker is unavailable**.

A uv installed elsewhere but absent from the activated environment's PATH is
reported missing, not borrowed automatically. Provision/evaluate the declared
requirements through the approved toolchain; do not downgrade merely because
network/cache inputs are unavailable. Source constraints are current requirements,
not a claim that each dependency is the newest release.

## 2. Resolve deliberately, then install from reviewed locks

```sh
# These may need an approved networked environment and compatible tools.
scripts/bootstrap-dev.sh --resolve-locks --scope python
scripts/bootstrap-dev.sh --resolve-locks --scope web
# Review and commit real uv.lock/pnpm-lock.yaml and any manifest changes.
scripts/bootstrap-dev.sh --install
# A complete approved local cache can be used without registry access:
scripts/bootstrap-dev.sh --install --scope python --offline
```

`--resolve-locks` calls `uv lock` / `pnpm install --lockfile-only --ignore-scripts`
under existing source constraints. It does not synchronize the Python environment
or install Node packages into `node_modules`. Resolution may run Python build
metadata hooks and change manifests/locks; inspect every diff, including partial
changes after failure. It does not automatically upgrade existing reviewed pins
or claim that candidates passed ADR 0013 compatibility/security review.

`--install` requires all selected lockfiles before starting either manager. It
uses `uv sync --locked --all-packages --all-groups` and pnpm
`install --frozen-lockfile`. Missing/stale locks fail instead of silently resolving.
The existing pnpm `onlyBuiltDependencies: [esbuild]` policy remains intact.
Both modes accept `--scope python|web|all` (default all) and `--offline` (cache only).
Neither needs Docker, prepares service configuration or migrates data.

uv uses the activated interpreter with automatic Python downloads disabled,
but installs into workspace `.venv`, **not the active Conda environment**.
Selected caches live under `.cache`; unsafe linked/non-owned targets are rejected.
No arbitrary destination/force/reset/overwrite flag is provided. Package-manager
operations are not a transaction across both ecosystems: partial output after a
failure is preserved for review, not automatically deleted or rolled back.

The wrapper invokes isolated Python (`-I -B`) and filters child environment
variables, including service/provider credentials, `PYTHONPATH`, `NODE_OPTIONS`
and runtime overrides. Dependency operations reject inherited registry/config
overrides: review them rather than silently falling back to a different index.
Startup rejects inherited Docker endpoint/context overrides for the same reason.
Known package-manager auto-
fetching is disabled for version probes. Trusted project/user tool configuration,
installed executables and dependency/build code can still access local files;
this is not a hermetic/public-only build or a credential sandbox. Public components
have separate standalone workflows; private bootstrap is never a public dependency.

## 3. Prepare only new local service configuration

```sh
scripts/bootstrap-dev.sh --prepare-env
```

This explicitly copies the tracked example to ignored `env/development.env` only
when it does not exist, with mode **0600**. Existing files are not read, merged,
overwritten or chmodded by preparation. Review/merge changes privately and never
commit the real file. If an existing file is too permissive, review its contents
and intentionally restrict it before starting. Linked/hardlinked/non-regular or
non-owned targets are rejected, including linked parents.

Keep `HIPERCARE_AI_MODEL_CALLS_ENABLED` and
`HIPERCARE_AI_HIPERHEALTH_EXECUTION_ENABLED` false, external EHR disabled and model/
stage/use-case allowlists empty. Startup accepts only simple `KEY=value` assignments
with optional matched outer quotes, no duplicates; use the maintained example's
format. Bootstrap will not enable synthetic FHIR/workflow enqueue just to make a
check pass. The existing deterministic no-content document smoke flag does not
permit clinical data, model execution or a production Connected adapter.

## 4. Explicit service startup — only when Docker is available

```sh
scripts/bootstrap-dev.sh --check --containers
scripts/bootstrap-dev.sh --start
```

Startup validates the owned, restricted local development env file, required
keys, inactive feature gates and private Compose DB/broker endpoints. It selects
only Sugar's development profile. A context inspection must identify a local Unix
Docker socket; that socket is pinned for the command. Remote TCP/SSH contexts and
ambient `DOCKER_HOST`/context/config overrides are not accepted as local development.
Explicitly select and review a local context instead of asking bootstrap to
silently override a target. Windows/
remote workflows require separate review; a local socket is not proof of daemon
identity or production safety.

The start path requires Docker/Sugar, not host uv/pnpm or a host dependency install.
It invokes configuration validation and `up --build -d`, **never a migration**.
A successful start command does not prove that any service is healthy or that the
schema is ready. Root locks, frozen image/CI builds and actual container acceptance
are still outstanding; existing unlocked image builds remain provisional.

## 5. Review targets/backups and migrate explicitly

After checking the selected development context, volumes, separate databases,
backup/recovery needs and pending migration plan, the operator may run:

```sh
sugar --profile development compose exec --services pipeline-api \
  --options="python manage.py showmigrations --plan"
sugar --profile development compose exec --services ehrfire-api \
  --options="python manage.py showmigrations --plan"
# Explicit mutation only after that review; never automatic startup behavior:
sugar --profile development compose exec --services pipeline-api \
  --options="python manage.py migrate --noinput"
sugar --profile development compose exec --services ehrfire-api \
  --options="python manage.py migrate --noinput"
```

Recheck the Docker context for these direct operator commands; they are not
executed by or covered by bootstrap's pinned-socket invocation. For retained data,
follow the deployment/recovery runbooks and approved role separation. Never drop a
database, delete audit receipts, reverse a retained-data migration or use `down -v`
as an upgrade workaround. No retained database was migrated for this change.

Then check `http://localhost:3000/api/v1/health/` and each backend's documented
readiness checks. Keep role/tenant/object authorization and separate cookies/keys
intact; HTTP health is not clinical readiness. Optional Flower is private,
loopback-only and identifier-only; never expose it or use real patient data.
Stop services with `sugar --profile development compose down`, without `-v`.

## Validation and troubleshooting

```sh
mkdir -p .cache
python -m unittest discover -s scripts/tests -p 'test_*.py'
scripts/check.sh  # Requires the resolved declared toolchain.
# Docker-only, explicitly disposable; skip while Docker is unavailable:
scripts/test-integration.sh --disposable
```

Unit tests fake package managers/Compose and operate on new synthetic temporary
files. They do not prove installation, Docker startup, PostgreSQL concurrency or
RabbitMQ delivery. Eager Celery tests do not replace the disposable broker test.

### Formatting and generated artifacts

Run `pnpm format:check` to check formatting and `pnpm format` to apply the
repository's Prettier configuration. Review the diff; formatting is not permission
to change schema meaning, clinical policy, fixtures or publication status.

Exact-byte generated outputs are individually excluded in `.prettierignore`:

| Outputs                                          | Canonical check (already included in `scripts/check.sh`)                                  |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| Pipeline TypeScript DTO schema                   | `scripts/generate-pipeline-client.py --check`                                             |
| EHRFire OpenAPI copies and TypeScript DTO schema | `projects/ehrfire/scripts/generate-api-contracts.py --check`                              |
| EHRFire resource-change event schemas            | `projects/ehrfire/scripts/generate-event-schema.py --check`                               |
| EHRFire JSON resource-support matrix             | `projects/ehrfire/scripts/generate-support-matrix.py --check`                             |
| Inactive R5 hybrid manifest                      | `projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check` |

These exclusions preserve deterministic Python-only generation without requiring
frontend tools in reusable backend packages. They do not suppress generator
freshness or conformance gates. The diagnostic R5 check is not input/clinical
acceptance. Hand-maintained JSON, ordinary synthetic fixtures and the converter's
semantically checked configuration schema remain formatted by Prettier. The one
additional explicit exclusion is `observation-hybrid.json`: its high-precision
decimal trailing zeros are intentional wire-fidelity test data, not formatting.
`test_lossless_selected_projection_and_residual_content` checks their preservation.
Do not replace the explicit paths with broad JSON, fixture or generated-directory
exclusions, or weaken the precision assertion to satisfy a formatter.

Formatting an intended-public source file changes its extraction hash. Revalidate
the current candidates; preserve historical evidence fingerprints rather than
rewriting them or claiming that an earlier snapshot covers new bytes.

Bootstrap suppresses raw package-manager/Compose output because it can contain
credentials or expanded configuration. A failure returns a sanitized message,
stops the next action and leaves partial local state intact. Diagnose with the
corresponding documented command in a protected terminal; direct commands bypass
the wrapper, so preserve the workspace `.venv` target, active interpreter, lock
enforcement and reviewed registry/endpoint selection. Do not paste raw logs or
env contents into routine CI/support output. Do not relax locks or security checks
as an automatic fallback.

[ADR 0015](../adr/0015-explicit-developer-bootstrap.md) records defaults and future
alternatives. [Validation evidence](../validation/m01-developer-bootstrap.md)
separates implemented source from outstanding toolchain/runtime acceptance.
