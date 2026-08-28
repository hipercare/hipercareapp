# FHIR boundary

HiPerCare will use FHIR R4 profiles at approved external integration boundaries and SMART App
Launch or Backend Services with the narrowest required scopes. The internal Django domain model is
not a FHIR server schema.

The foundation repository port has two adapters:

- `native`, which resolves a tenant-scoped Django patient and creates an opaque snapshot manifest;
- `synthetic-fhir`, which implements the same minimum contract for deterministic tests and is
  rejected outside test/CI settings.

Neither is a public FHIR server. No implementation guide, national profile, production EHR vendor,
terminology set, or conformance resource is selected yet. Add synthetic FHIR R4 resources and
profile validation with the first approved integration. Persist an adapter conformance record and
fail unsupported operations closed. Do not publish a `CapabilityStatement` for behavior the system
does not implement.
