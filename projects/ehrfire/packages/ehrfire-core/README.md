# EHRFire Core

Reusable Django applications for EHRFire.

The current milestone implements tenant membership and a bounded FHIR R5
resource kernel for synthetic `Patient`, `Encounter`, and `Observation`
resources. It preserves immutable JSON history, selected derived search
indexes, recursive tenant-local reference checks, logical-deletion tombstones,
hashed create-idempotency records, payload-free transactional outbox events,
and append-only access and mutation audit. It contains no HiPerCare imports or
HTTP composition root and is not a complete FHIR server or production-ready
EHRFire release. Outbox publication, official conformance, terminology, and
production authorization remain outside this kernel.

License: Apache-2.0.
