# Standalone source workspace

EHRFire's Django distributions do not require a product frontend, private policy
package, Pipeline database, private package index or container. Current local
extraction retains the `projects/ehrfire` source layout and the generic converter
as explicit members of a public-intended Python workspace. The browser client is
separate and is not needed to build or import the backend.

The declared baseline is Python 3.14 / Django 6. Exact dependency locks, official
FHIR package integrity and clean installed-wheel acceptance remain unresolved;
do not describe these commands as executed release evidence. No production or
clinical use is supported. Use only synthetic data and retain default-deny policy.

## Source and installed-package checks

From an isolated extracted workspace after approved dependency resolution:

```bash
uv sync --all-packages --all-groups --all-extras
uv run --package ehrfire-api --group test pytest -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests
uv run --package ehrfire-client pytest -c projects/ehrfire/packages/client/pyproject.toml projects/ehrfire/packages/client/tests
uv run --package ehrfire-security pytest -c projects/ehrfire/packages/security/pyproject.toml projects/ehrfire/packages/security/tests
uv run --package ehrfire-fhir-r5 --group test pytest -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests
uv run --package pydantic-djmodel --group test pytest -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-api-contracts.py --check
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-event-schema.py --check
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-support-matrix.py --check
```

Build each distribution with `uv build --no-sources PACKAGE_PATH`. Inspect wheel
and sdist contents, versions, licenses/notices and dependencies before installing
the built wheels together into a fresh environment with the declared test tools.
Re-run tests without source-path injection/private imports. Source-tree tests,
syntax compilation or a successful wheel build alone are not this acceptance.
FHIR/profile validation, PostgreSQL concurrency and actual service recovery need
separate evidence. The access evaluation package is optional and retains its
pending private license; installing it does not grant clinical permission.

## Configuration and migrations

The reference project is `projects/ehrfire/apps/api/manage.py`. Supply explicit
environment/service settings and protected credentials outside source. Keep the
authorization backend default-denied until an approved implementation, identity
and clinical policy exist. Do not turn test-only permit backends into a runtime
feature. Configure the generic security package's explicit environment/service
identity, private session database and safe deployment checks; source safety
controls do not provide OIDC or production TLS themselves.

Preserve `emrfire_tenancy` / `emrfire_fhir_store` labels, SQL names, content types
and migration keys. They are retained-data identities, not cosmetic rename work.
The optional access and generic session-security apps own additive migration
namespaces. Do not replace migration history or regenerate an initial migration
to make an existing installation fit a new package layout.

Before a future operator upgrade: verify exact package/version provenance, take
and test an approved backup, inspect `makemigrations --check --dry-run` and
`migrate --plan`, and rehearse the combined graph on isolated synthetic copies.
An accountable operator applies approved migrations explicitly, never during
application import, build or container startup. Session-fence rollout requires
reauthentication of pre-fence sessions; coordinate service upgrades accordingly.
Never delete a database/volume or discard old versions to work around failures.
No retained migration, backup or production upgrade is authorized by this guide.

See [release ownership and support](../RELEASE.md), [security](../SECURITY.md),
[kernel operations](kernel-operations.md) and [API limitations](api-contracts.md).
