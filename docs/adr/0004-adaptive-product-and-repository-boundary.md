# ADR 0004: Adaptive product and clinical repository boundary

- Status: Superseded in part by ADR 0010; adaptive authorization remains reusable
- Date: 2026-08-18

## Context

HiPerCare must support a physician, a clinic, or a hospital without exposing every hospital
concept to every user. A hospital should not require HiPerCare to become a complete hospital
information system before it can use the encounter and AI workspace. At the same time, a solo or
clinic deployment may need a native clinical record.

## Decision

HiPerCare has two deployment modes in one codebase:

- **Native:** Django/PostgreSQL is the authoritative clinical repository.
- **Connected:** an explicitly selected external EHR is authoritative; HiPerCare owns product
  context, authorization, AI governance, jobs, audit, and reconciliation only.

Every organization has at most one active `DeploymentConfiguration`. Its profile supplies a bounded
capability catalogue, while the persisted enabled list and the member's role narrow that catalogue.
An absent or inactive configuration grants no capabilities. Resource, relationship, purpose-of-use,
consent, and state policy must further narrow every future operation.

The initial repository port implements only context resolution and a minimum-data snapshot manifest.
The native adapter and a test-only synthetic FHIR R4 adapter run the same contract test. Unknown or
inactive adapters fail closed. Signed-document and wider FHIR operations will be added only with the
first approved encounter workflow; the interface must not become a pretend universal EHR API.

The organization hierarchy supports facilities, departments, and nested care locations. Solo and
clinic configurations may use implicit records so the UI can hide unnecessary hierarchy.

## Consequences

- Web and mobile clients consume server-computed capabilities but cannot treat them as authorization.
- Connected deployments do not create a shadow chart in HiPerCare.
- Hospital-native activation is rejected until separately validated modules exist.
- A real EHR adapter requires a selected vendor, synthetic vertical slice, conformance record,
  conflict/reconciliation behavior, and another ADR.
- No clinical endpoint is enabled by this decision.
