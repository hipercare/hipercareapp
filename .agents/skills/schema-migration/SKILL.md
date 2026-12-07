---
name: schema-migration
description: >
  How to safely add or change Django models in this repo. Use when adding a new
  field, model, constraint, or index to any Django app.
---

# Schema Migration

**Use whenever a Django model is added or changed.** Apply
[minimal-change](../minimal-change/SKILL.md) — add only what the feature needs.

## Steps

1. **Decide which package owns the model.** Use
   [architecture](../architecture/SKILL.md). EHRFire models go in
   `projects/ehrfire/packages/ehrfire-core/`; Pipeline models go in
   `services/pipeline/api/src/hipercare/<app>/models.py`.

2. **Check if the model needs to be append-only.** In this repo, several model
   classes override `.save()`, `.update()`, and `.delete()` to raise `TypeError`
   because they form an immutable audit or evidence chain:
   - `FhirResourceVersion` — append-only
   - `FhirAuditEvent` — append-only
   - `FhirOutboxEvent` — append-only (delivery fields only are mutable)
   - `FhirIdempotencyRecord` — append-only
   - `FhirReferenceIndex` — append-only

   If you are adding a model that records clinical evidence, it should follow
   this pattern. If mutable, explain why in a comment.

3. **Write the model change.** Follow existing patterns in `models.py`:
   - Use `UUIDTimeStampedModel` as the base class where appropriate
   - Add `UniqueConstraint` and `CheckConstraint` in `Meta.constraints` rather
     than relying only on application-level validation
   - Name constraints with the existing prefix convention:
     - EHRFire: `emrfire_fhir_<table>_<purpose>` (keep the `emrfire_` prefix)
     - EHRFire access: `ehrfire_<table>_<purpose>`
     - Pipeline: `hipercare_<table>_<purpose>`

4. **Generate the migration.**

   ```bash
   conda activate hipercare

   # For EHRFire core
   python projects/ehrfire/apps/api/manage.py makemigrations

   # For Pipeline API
   python services/pipeline/api/manage.py makemigrations

   # For the access extension
   DJANGO_SETTINGS_MODULE=tests.access_test_settings \
     python -m django makemigrations ehrfire_access
   ```

5. **Review the generated migration.** Check:
   - Migration is additive (no `DROP`, no `ALTER COLUMN` removing data)
   - Constraint names match the convention
   - Indexes are present for foreign keys used in queries
   - The migration applies cleanly to SQLite (for local tests):
     ```bash
     python -m pytest projects/ehrfire/apps/api/tests/test_migration_upgrade.py -x
     ```

6. **Never delete retained data.** If you need to remove a field or table from
   a database that may have existing rows, that requires an explicit
   migration runbook and user approval — never do it as part of a feature PR.
   See `AGENTS.md`: "Avoid destructive volume or database operations."

7. **Run the full package test suite.**
   ```bash
   python -m pytest projects/ehrfire/apps/api/tests/ -x
   # or
   python -m pytest services/pipeline/api/tests/ -x
   ```

## Naming conventions

| Element                   | Convention                                 | Example                            |
| ------------------------- | ------------------------------------------ | ---------------------------------- |
| EHRFire table prefix      | `emrfire_` (legacy, intentional)           | `emrfire_fhir_resource`            |
| EHRFire constraint        | `emrfire_fhir_<table>_<purpose>`           | `emrfire_fhir_resource_type_valid` |
| EHRFire access constraint | `ehrfire_<table>_<purpose>`                | `ehrfire_audit_sequence_uniq`      |
| Pipeline table            | `hipercare_<app>_<model>` (Django default) | `hipercare_jobs_asyncjob`          |

**Do not rename existing constraint or table names.** They are retained-data
identities. See `AGENTS.md`.

## Anti-patterns

| Avoid                                                                         | Prefer                                             |
| ----------------------------------------------------------------------------- | -------------------------------------------------- |
| Skipping `CheckConstraint` for validated enums                                | Add DB-level constraint + application validation   |
| `ALTER COLUMN` or `DROP` on a retained table                                  | Additive migrations only                           |
| Mutable model for clinical evidence                                           | Use append-only pattern with `TypeError` overrides |
| Naming new EHRFire constraints with `ehrfire_` when the table uses `emrfire_` | Match the existing prefix on that table            |

## Exit condition

The model change is written, the migration is generated and reviewed, the
migration applies to SQLite without errors, and the package test suite passes.
