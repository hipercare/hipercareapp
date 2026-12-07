# HiPerCare

HiPerCare is a source-available clinical-workflow and clinician decision-support
product being rebuilt around **EHRFire**, a reusable backend-only FHIR R5
Django/DRF project. Public-ready core/REST packages can be installed into an
isolated private Django composition; EHRFire and Pipeline are the selected two
backend deployments, with separate databases and separate frontend services.
All pieces remain independently packaged subprojects of this public monorepo.

The immediate deliverable is a **non-production, synthetic-data demonstration
MVP** for physicians and investors, not an approved clinical system. Keep the
core generic until a concrete client/use case is found. US-first market intent
does not select a state or imply nationwide clinical readiness. Client-specific
workflow/policy and production-review decisions are deferred and do not block
M01's generic foundation work.

[ADR 0012](docs/adr/0012-ehrfire-packages-and-two-backend-composition.md) records
that direction and supersedes the conflicting portions of ADRs 0010/0011.
[ADR 0013](docs/adr/0013-latest-compatible-dependency-policy.md) retains Django
6/Python 3.14 while evaluating newest compatible dependencies first.

**M01 source foundations are implemented; runtime acceptance remains open.**
M00's remaining client/clinical/release decisions are deferred, not prerequisites
for this synthetic MVP. No clinical workflow, model call or release is approved.
See [PLAN.md](PLAN.md), the [migration map](docs/architecture/ehrfire-migration.md)
and [M01 validation record](docs/validation/m01-foundation.md).

## Current repository

- `projects/ehrfire` — Apache-2.0 backend-only R5/core/REST/reference packages.
- The standalone frontend is maintained in [OpenCareStack EHRFire](https://github.com/opencarestack/ehrfire).
- `extensions/ehrfire_access` — intended-public, deny-only authorization scaffold;
  exact release license remains pending.
- `extensions/hipercare_access_policies` — private, empty policy registry.
- `services/ehrfire` — thin private EHRFire Django composition and chart database.
- `services/pipeline/api` — private product/capabilities/audit/AsyncJob Django API;
  retains `hipercare` / `hipercare_core` Python and migration identities.
- `services/pipeline/worker` — isolated non-HTTP Celery/HiperHealth worker; no
  enabled clinical task, chart credentials or provider egress.
- `packages/pydantic-djmodel` — generic MIT build-time model generator with
  original OSL Incubator provenance retained.
- `apps/web`, `apps/mobile` — separate private client foundations; no offline PHI.
- `packages` — contracts, generated product client, design tokens and fixtures.
- `publication` — component inventory; publishing/mirroring disabled.
- `infra`, `services/n8n`, `docs` — private deployment, optional inactive external
  integrations, decision records, safety documentation and runbooks.

## Current implementation

The first v2 slice includes:

- exact `fhir.resources==8.3.0` implementation pin for FHIR R5 models;
- an official `hl7.fhir.r5.core#5.0.0` package manifest whose artifact checksum
  remains unresolved because the implementation environment could not reach
  the registry;
- validation and bounded search extraction for synthetic `Patient`,
  `Encounter`, and `Observation` resources;
- tenant membership plus immutable resource versions, content hashes, profile
  metadata, logical-deletion tombstones, append-only access/mutation audit,
  hashed create-idempotency records, payload-free transactional mutation
  outbox rows, and derived token/string/date/reference search rows;
- policy-gated create/read/update/delete/history/search FHIR endpoints; all
  clinical access denies by default, including authenticated tenant members;
- a public, deliberately limited R5 `CapabilityStatement`;
- generic deterministic Django source/manifest generation and schema-diff
  classification without `django.setup()` or runtime model creation;
- automated open-source dependency-direction, extraction-smoke, and FHIR-lock
  checks;
- an AI worker image/Compose service with no inbound HTTP port.

These items remain disabled or incomplete:

- production identity, consent/retention policy, terminology selection, and
  jurisdictional profiles;
- a clinician workflow or signed clinical document;
- complete FHIR conformance and official validator evidence;
- model execution or provider calls;
- R4, SMART, OpenEMR, or other external-EHR compatibility;
- production health data or clinical deployment.

See [`docs/implementation-status.md`](docs/implementation-status.md) for the
maintained inventory.

## Current prerequisites

Local Python development uses the activated **Conda `hipercare` environment
itself**, not a project `.venv`. Bootstrap validates the target; checks never
install missing dependencies implicitly. Existing `.venv` files are not deleted.
See [ADR 0016](docs/adr/0016-conda-native-local-development.md).

- Node.js 24 LTS and pnpm 11.22
- Python 3.14 and uv 0.8.22+
- Docker Engine 27+, Compose 2.32+ and `containers-sugar==1.19.2` only for
  explicitly requested container operations, not dependency setup

```bash
conda env update -f conda.yaml
conda activate hipercare
scripts/bootstrap-dev.sh
# Read-only by default; missing tools/locks produce a diagnostic exit 2.
# Once the declared tools are available:
scripts/bootstrap-dev.sh --resolve-locks  # Explicit resolution; review all diffs.
scripts/bootstrap-dev.sh --install       # Existing locks only; no Docker.
scripts/check.sh
```

Use `--scope python` for backend dependency work without Node/pnpm, or
`--scope web` for frontend dependencies. `--offline` makes resolution/installation
cache-only. Current locks/runtime acceptance remain open; these commands do not
claim successful provisioning. Environment preparation and service startup are
separate opt-in steps, and startup no longer runs database migrations. See the
[local development runbook](docs/runbooks/local-development.md) and
[ADR 0015 assumptions/alternatives](docs/adr/0015-explicit-developer-bootstrap.md).

M00 engineering readiness checks (standard library only):

```bash
python3 scripts/check-m00-readiness.py
python3 -m unittest discover -s scripts/tests -p 'test_m00_readiness.py'
# Release/acceptance gate: intentionally fails until all required approvals exist.
python3 scripts/check-m00-readiness.py --require-complete
```

The normal check validates evidence/status consistency, not clinical readiness.
The strict check includes deferred full-scope approvals and is not a prerequisite
for synthetic MVP infrastructure.
Focused runtime checks (require resolved declared dependencies):

```bash
scripts/conda-run.sh uv run --package pydantic-djmodel python -m pytest \
  -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests
scripts/conda-run.sh uv run --package ehrfire-fhir-r5 python -m pytest \
  -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests
scripts/conda-run.sh uv run --package ehrfire-api python -m pytest \
  -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests
scripts/conda-run.sh uv run python scripts/check-open-source-boundaries.py
scripts/conda-run.sh uv run python scripts/check-ehrfire-extraction.py
scripts/conda-run.sh uv run python scripts/validate-fhir-package-lock.py
```

No generated environment file, credentials, identifiable data, or production
clinical document may be committed.

Disposable verification only (never use retained operator volumes):

```bash
scripts/test-standalone.sh
scripts/test-integration.sh --disposable
scripts/restore-smoke-test.sh --disposable
```

The edge routes `/api/*` to Pipeline and `/fhir/*` to EHRFire. No custom BFF or
production identity integration is enabled. Sessions/cookies and databases are
separate; clients cannot select policy decisions or contact the broker/database.
Locks and exact-matrix/container acceptance remain blocked in the current host;
see the validation record before claiming a working deployment.

## License and clinical notice

HiPerCare is licensed under [BUSL-1.1](LICENSE), transitioning per version to
[BSD-3-Clause](LICENSE-BSD-3-Clause) after two years. Commercial production use
and competing production services require separate authorization before the
Change Date. See [licensing details](LICENSE-README.md). EHRFire under
`projects/ehrfire` is Apache-2.0 and `packages/pydantic-djmodel` is MIT;
separately licensed components, dependencies and generated artifacts retain
their own terms and notices. Independent release packaging still requires the
recorded license/provenance review.

This repository is engineering work, not medical, legal, or regulatory advice,
and is not approved for production health data or clinical use.
