# EHRFire

EHRFire is an extraction-ready, Apache-2.0, FHIR R5-first clinical-record
platform under active development inside the HiPerCare monorepo. It is designed
to run independently, move to its own repository, and support products other
than HiPerCare. EHRFire never depends on proprietary HiPerCare modules or
services.

The separate frontend and public capability metadata use `EHRFire` by default.
Operators can configure a different visible product name without changing
stable packages, migrations, or release provenance. See
[`docs/branding.md`](docs/branding.md).

Current scope:

- Django 6 and Django REST Framework as the only HTTP backend.
- Exact FHIR R5 `5.0.0` boundary.
- Tenant-bound, immutable resource history in PostgreSQL-compatible JSON fields.
- Explicit derived indexes for the first Patient, Encounter, and Observation searches.
- Five additional foundation resources have policy-bound synthetic repository
  support, not REST exposure. Six clinical candidates have offline structure
  tests only. See the [resource/profile support matrix](docs/resource-support.md).
- Replay-safe creates, optimistic updates/deletes, deletion tombstones, recursive
  policy-aware local-reference indexing, and content-free transactional outbox records.
- Versioned evidence/Provenance, chained access audit and an EHR-owned leased
  polling dispatcher (no delivery transport selected). See
  [kernel operations](docs/kernel-operations.md).
- No frontend or Node dependency. The retained shell lives at `apps/ehrfire-web`.
- Default-deny authorization and allowlisted `/healthz`, `/readyz` and R5 metadata.
- Generated OpenAPI/Python/browser contracts, server-controlled response metadata,
  body-only bounded search and an isolated Django-free snapshot client. Bounded
  batch/transactions are disabled by default; workload snapshots have no selected
  authenticator. See [API contracts and limitations](docs/api-contracts.md).
- Synthetic data only.
- Authorization v1.1 supports bounded exact-version SQL predicates and minimal
  authorized evidence for optional access extensions, without depending on any
  concrete extension or private policy. Default chart access still denies.

The current code is an engineering foundation. It is not a complete FHIR
server, certified health IT, medical advice, or approved for production
clinical use.

## Workspace checks

For a public-only source copy, see the [standalone guide](docs/standalone.md).
The commands below are specifically for the current enclosing monorepo.

From the HiPerCare monorepo root, after resolving the committed workspace with
the pinned `uv`/`pnpm` toolchain:

```bash
uv run --package pydantic-djmodel pytest \
  -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests
uv run --package ehrfire-fhir-r5 pytest \
  -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests
uv run --package ehrfire-api --group test pytest \
  -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-api-contracts.py --check
uv run --package ehrfire-client pytest \
  -c projects/ehrfire/packages/client/pyproject.toml projects/ehrfire/packages/client/tests
uv run --package ehrfire-api python projects/ehrfire/apps/api/manage.py makemigrations --check --dry-run
uv run python scripts/check-ehrfire-extraction.py
```

The official FHIR package checksum is intentionally unresolved in
`packages/fhir-r5/fhir-package-lock.json` because the implementation environment
could not reach the package registry. It must be downloaded, verified, vendored
or cached according to policy, and locked before claiming conformance.

License: Apache-2.0; see `LICENSE` and `NOTICE`. Each independently built Python
distribution carries a copy of the license text. Third-party components and
generated artifacts retain their own terms and notices.

## M01 deployment boundary

The reference Django project can boot with only these public backend packages.
`EHRFIRE_AUTHORIZATION_BACKEND` is a settings-selected core protocol; missing
selection denies clinical access, invalid selection fails startup, and backend
errors/unknown obligations deny. No shipped backend grants clinical access.
The test-only permit backend is excluded from wheels. Clinical code must use
core repository services with explicit verified authorization context.

Django labels `emrfire_tenancy` / `emrfire_fhir_store`, SQL identifiers and existing
migration keys intentionally remain stable. See the monorepo migration runbook
before using retained data. Do not change labels just to match the new imports.

## Local release preparation

See [ownership, security/support and release gates](RELEASE.md) and the
[unreleased changelog](CHANGELOG.md). The private monorepo remains canonical;
no publication, external repository or public support promise is enabled.
