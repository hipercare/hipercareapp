# FHIR R5 boundary

ADR 0010 selects FHIR R5 `5.0.0` as the first canonical clinical-resource
version for EMRFire. There is no initial R4,
OpenEMR, or SMART compatibility promise.

The maintained implementation is under:

- `projects/ehrfire/packages/fhir-r5` for pinned model validation and bounded search
  extraction;
- `projects/ehrfire/packages/ehrfire-core` for tenant-bound resource identity,
  immutable JSON history, and generated search rows;
- `projects/ehrfire/apps/api` for the deliberately limited FHIR R5 endpoint.

The official `hl7.fhir.r5.core#5.0.0` definitions are the conformance source of
truth. `fhir.resources==8.3.0` is a replaceable implementation dependency. The
official package checksum and selected jurisdictional profiles/terminology are
not yet resolved, so no conformance claim may be made.

Only `Patient`, `Encounter`, and `Observation` are present in the initial model
registry. Only the interactions and search parameters returned by the
`CapabilityStatement` are supported. Generated classes never activate an
endpoint automatically.

The existing synthetic FHIR R4/OpenEMR adapter is superseded transitional
source and must not be represented as part of the EMRFire boundary.
