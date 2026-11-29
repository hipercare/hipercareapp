---
name: testing-standards
description: >
  How to write and run tests in this repo. Use when writing new tests, reviewing
  test quality, or deciding where a test belongs.
---

# Testing Standards

**Use when writing new tests or reviewing whether existing tests are adequate.**
Apply [minimal-change](../minimal-change/SKILL.md) — add only the tests that
cover genuinely new behaviour.

## Which runner goes where

| Package / path                            | Runner   | Command                                                             |
| ----------------------------------------- | -------- | ------------------------------------------------------------------- |
| `projects/ehrfire/apps/api/`              | pytest   | `python -m pytest projects/ehrfire/apps/api/tests/ -x`              |
| `projects/ehrfire/packages/ehrfire-core/` | pytest   | `python -m pytest projects/ehrfire/packages/ehrfire-core/tests/ -x` |
| `projects/ehrfire/packages/fhir-r5/`      | pytest   | `python -m pytest projects/ehrfire/packages/fhir-r5/tests/ -x`      |
| `projects/ehrfire/packages/security/`     | pytest   | `python -m pytest projects/ehrfire/packages/security/tests/ -x`     |
| `extensions/ehrfire_access/`              | pytest   | `python -m pytest extensions/ehrfire_access/tests/ -x`              |
| `services/pipeline/api/`                  | pytest   | `python -m pytest services/pipeline/api/tests/ -x`                  |
| `services/pipeline/worker/`               | pytest   | `python -m pytest services/pipeline/worker/tests/ -x`               |
| `packages/pydantic-djmodel/`              | pytest   | `python -m pytest packages/pydantic-djmodel/tests/ -x`              |
| `apps/web/`                               | vitest   | `pnpm --filter @hipercare/web test`                                 |
| `apps/ehrfire-web/`                       | vitest   | `pnpm --filter @ehrfire/web test`                                   |
| `packages/api-client/`                    | vitest   | `pnpm --filter @hipercare/api-client test`                          |
| Root scripts                              | unittest | `python -m unittest discover -s scripts/tests`                      |

**Always activate the Conda environment before running Python tests:**

```bash
conda activate hipercare
```

## Rules for new tests

1. **Synthetic data only.** Tests must never contain real patient names, real
   medical record numbers, real identifiers, or production values.
   Use names like `demo-a`, `SYN-001`, `Demo Patient A`.

2. **SQLite for unit tests, explicit skip for PostgreSQL.** Django tests in this
   repo use SQLite (via `settings_test.py`) for fast local runs. Tests that
   require PostgreSQL-specific behaviour (concurrent writes, advisory locks,
   check constraints enforcement) must use `pytest.mark.skip` with an explicit
   reason:

   ```python
   @pytest.mark.skip(reason="Requires PostgreSQL — run against infra/compose/ci.yaml")
   def test_concurrent_version_conflict(): ...
   ```

3. **Use the synthetic backend, not live backends.** For EHRFire API tests,
   use the existing `tests/synthetic_backend.py` fixture:

   ```python
   from tests.synthetic_backend import synthetic_permit_backend
   ```

   This is the approved test-only permit policy. Never use it outside tests.

4. **Append-only models: test that mutations raise.** When testing models like
   `FhirResourceVersion` or `FhirAuditEvent`, confirm that `.update()` and
   `.delete()` raise `TypeError`:

   ```python
   with pytest.raises(TypeError):
       FhirResourceVersion.objects.filter(...).update(payload={})
   ```

5. **Do not duplicate existing coverage.** Before writing a new test, check
   whether the behaviour is already tested in a different file. Run:

   ```bash
   grep -r "test_<behaviour>" projects/ehrfire/apps/api/tests/
   ```

6. **Test the right package.** A test for `ehrfire_core` behaviour goes in
   `projects/ehrfire/packages/ehrfire-core/tests/`, not in the API test suite.
   The API tests cover HTTP behaviour, not domain logic.

## Anti-patterns

| Avoid                                             | Prefer                                                        |
| ------------------------------------------------- | ------------------------------------------------------------- |
| Testing Django internals (ORM save/filter)        | Test domain behaviour (create resource → audit event written) |
| Real PHI or production identifiers in fixtures    | Synthetic: `demo-a`, `SYN-001`                                |
| `@pytest.skip` without a reason                   | `pytest.mark.skip(reason="Requires PostgreSQL")`              |
| A single test file covering multiple packages     | One test module per package                                   |
| Importing `synthetic_backend` outside of `tests/` | Test-only; never in production code                           |

## Exit condition

New tests cover the new behaviour, use synthetic data, run with the correct
runner, and pass locally. No existing test was broken.
