# EHRFire Core

Reusable Apache-2.0 Django applications for EHRFire, without proprietary imports,
frontends or an HTTP composition root.

The synthetic-only Patient/Encounter/Observation kernel includes mandatory policy
context, tenant/membership ceilings, immutable JSON versions, ETags, hashed create
idempotency, deletion tombstones and selected search indexes. New versions retain
versioned stewardship placeholders, policy evidence, immutable R5 Provenance
snapshots and reference-resolution evidence. Access/mutation audit has an internal
R5 AuditEvent representation and a tenant-local hash chain. These are not new
FHIR endpoints, clinical signatures or complete conformance/security claims.

An EHR-owned polling dispatcher adds fenced leases, bounded retries, dead letters,
aggregate status and transactional consumer receipts. No transport is selected;
there is no automatic broker/HTTP exposure or Pipeline task dependency. Event
schemas are packaged under `ehrfire_core/schemas`. See the extraction-local
[operations guide](../../docs/kernel-operations.md) for contracts and limitations.

The bridge to static Patient/Observation projections requires accepted artifacts;
it never uses diagnostic mode. Neither backend installs those artifacts. Clinical
policy/Consent, official profiles/terminology, production roles/retention and
live delivery remain unapproved. Default-deny authorization is unchanged.

Additive migrations preserve retained labels/data. PostgreSQL guard SQL is
maintained but has not been executed in the local diagnostic environment.
Alternate-version SQLite tests are not declared-matrix/PostgreSQL acceptance.
