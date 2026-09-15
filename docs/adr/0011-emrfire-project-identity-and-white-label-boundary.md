# ADR 0011: EMRFire project identity and white-label boundary

- Status: Accepted historical decision; superseded in part by ADR 0012 for the EMRFire name/namespaces and bundled frontend direction
- Date: 2026-09-05
- Extends: ADR 0010


See [ADR 0012](0012-ehrfire-packages-and-two-backend-composition.md) and
[ADR 0013](0013-latest-compatible-dependency-policy.md) for the current accepted
direction. Original decision text below is retained as history; runtime source
has not yet been migrated. Clinical, FHIR, licensing and safety gates remain.

## Context

ADR 0010 accepted an extraction-ready open-source FHIR R5 clinical-record
project but left its public identity undecided. The project will initially be
developed inside the HiPerCare monorepo and later moved to its own repository.
It must be useful both inside and outside the HiPerCare stack, and adopters
need to present their own product identity without forking core clinical code.

The implementation also needs stable technical identifiers. A visible tenant
brand, an open-source project name, Python imports, database identifiers, and
release attribution are different concerns and must not be conflated.

## Decision

- Name the independent project **EMRFire**. Use `emrfire` for repository,
  distribution, package, database, and other machine-readable identifiers and
  `EMRFIRE_` for its environment-variable namespace.
- Develop it temporarily at `projects/ehrfire`. Publish its Python components
  as `emrfire-api`, `emrfire-core`, and `emrfire-fhir-r5`, importing them as
  `emrfire_api`, `emrfire_core`, and `emrfire_fhir_r5`.
- Keep EMRFire independently buildable, testable, and releasable under
  Apache-2.0. It may not import HiPerCare modules, require proprietary package
  indexes, use HiPerCare credentials, or require HiPerCare services.
- Treat HiPerCare as a downstream consumer. It may compose installed EMRFire
  Django applications through documented public interfaces or use a separately
  deployed EMRFire server through versioned public APIs. EMRFire must not
  contain HiPerCare product policy.
- Make visible product identity configurable for white-label deployments. The
  default visible name is `EMRFire`; operators may configure another name,
  logo, theme, and domain without changing stable code or schema identifiers.
- Preserve required `LICENSE`, `NOTICE`, third-party attribution, release
  identity, and administrative security/version provenance in every
  distribution. White-labeling is not removal of attribution.
- Do not style `EMRFire` to imply that `FHIR` is part of its name, imitate the
  HL7 FHIR flame, or imply endorsement by HL7. Complete name, package, domain,
  and trademark clearance before public release.

## Consequences

- End users may see an operator-selected product identity while maintainers and
  administrators retain an unambiguous engine and release identity.
- Package and migration identifiers use the stable `emrfire` namespace and do
  not change for each downstream brand.
- Extraction checks must fail if EMRFire gains a proprietary HiPerCare import
  or dependency.
- Moving EMRFire to its own repository should require build/release wiring and
  dependency pinning, not source restructuring or namespace changes.
- The selected engineering name and source license do not themselves approve a
  public release or establish trademark availability.
