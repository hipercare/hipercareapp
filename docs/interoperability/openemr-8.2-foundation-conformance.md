# OpenEMR 8.2 foundation conformance target

Status: **Superseded by ADR 0010.** This historical synthetic contract is not
part of the selected R5-native EMRFire platform and is not evidence of conformance against
an OpenEMR deployment.

Version review: OpenEMR 8.3.0 was released on 2026-08-18, after ADR 0007
selected 8.2.0. The adapter remains pinned to 8.2.0 until the release owner
approves a supported exact image or a new ADR changes the target. Never reuse
this conformance record for 8.3.x without repeating the tests and reviews.

## Pinned boundary

| Item            | Foundation value                            |
| --------------- | ------------------------------------------- |
| Repository key  | `openemr-8-2`                               |
| Adapter version | `foundation-1`                              |
| FHIR version    | R4 `4.0.1`                                  |
| Operations      | `resolve-context`, `read-snapshot-manifest` |
| Transport       | Network-free synthetic test transport only  |
| Writes          | None                                        |

## Synthetic read contract

The adapter resolves a local tenant-scoped key through one unambiguous
`ExternalResourceLink`; it never assumes that a local UUID is an OpenEMR FHIR
identifier.

- `Patient/{id}` must have the expected `resourceType`, exact linked `id`,
  non-empty `meta.versionId`, and `managingOrganization` matching the configured
  external organization.
- When an encounter is requested, `Encounter/{id}` must have the expected type,
  exact linked ID, non-empty version, `subject` referencing that Patient, and
  `serviceProvider` referencing the same external organization.
- Both links must be in `synchronized` state. A stored source version that does
  not equal the observed `meta.versionId` is a conflict, not an implicit update.
- The resulting manifest contains source references and a SHA-256 digest over
  their exact versions. It contains no copied FHIR resource body.

## Not yet implemented or verified

- Exact digest-pinned OpenEMR 8.2.0 image/support selection, or an approved ADR
  and repeated conformance review for a newer release.
- OpenEMR CapabilityStatement/profile discovery and exact 8.2 endpoint behavior.
- SMART App Launch/OAuth registration, scopes, token lifecycle, or workload
  identity.
- Authenticated HTTPS transport, TLS trust policy, retry/rate-limit behavior,
  pagination, conditional requests, or vendor error mapping.
- Search, create, update, document write-back, subscriptions, bulk data, or
  reconciliation workers.
- United States profile/certification claims or Bolivian localization.

A production conformance record requires tests against the exact approved
OpenEMR image and configuration using synthetic patients. It must record the
CapabilityStatement, profiles, scopes, observed operations, unsupported
behavior, image digest, adapter version, test evidence, reviewer, and date.
