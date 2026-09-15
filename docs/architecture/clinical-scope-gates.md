# M00 clinical scope, conformance and release decision packet

Status: clinical/release decisions deliberately deferred; synthetic MVP engineering
may proceed. Date: 2026-09-14. Covers M00-T04/T05/T06/T07/T08.

## Confirmed current scope: demonstration MVP, not a clinical launch

The product owner is building a non-production MVP to gather physicians/medical
collaborators and investors and identify a concrete client/use case. Keep the
core generic and jurisdiction-neutral, with synthetic fixtures and honest demo
labels. The US is the first intended market; no state is selected. California
and New York are possible future candidates only, not approved deployments or
default policy packs. There is no claim of nationwide clinical readiness.

Generic package/service/frontend isolation, reproducible builds, database
migrations, R5/generator plumbing, tenant isolation, audit/history, fail-closed
interfaces and explicitly simulated product flows can be developed now. Actual
clinical workflows, patient data, external model execution, conformance claims,
production hosting and public publication remain separately gated. A demo must
not represent simulated results or planned controls as implemented capabilities.

Named clinical/privacy/legal/release reviewers, state-specific policy and the
first real workflow are not prerequisites for M01's synthetic infrastructure.
They remain deferred client/clinical-release decisions listed below. Existing
security and license obligations apply now; deferral is not permission to weaken
tenant controls, add real patient data, discard history or publish private code.

## First workflow and actor decision (D03)

Required decision record: accountable product/clinical reviewers; exact intended
use and excluded uses; patient population; actors and professional actions;
first non-AI clinician and patient journeys; accessibility/human-factors tests;
required FHIR resources/profiles; clinical content owner/version; failure and
conflict behavior; acceptance evidence and review date.

The existing synthetic Patient/Encounter/Observation kernel is engineering
input, not a selected clinical workflow. Organization and Practitioner in the
plan's first round-trip slice are proposed technical resource scope, not clinical
content approval. The historical dyspepsia AI documentation proposal must not
be selected implicitly. AI intended use/evaluation is a separate later gate.

## Patient access and jurisdiction decision (D04)

Required records: operating entities and launch jurisdictions; identity-proofing
and service/tenant bindings; patient self-access and exceptions; custodian versus
tenant topology; representatives/minors/incapacity transitions; categories and
sensitivity labels; care relationships; legal-authority/consent precedence;
grant conflict/delegation/redisclosure; retention/holds/amendment; emergency access,
notification and audit review. Identify the accountable reviewers and exact
versioned policy pack; do not populate these from engineering assumptions.

`us/foundation-1` and `bo/foundation-1` remain identity-only. Neither approves
launch in that country or encodes the policy above. No global patient lookup,
cross-tenant access grant or exception to self-access is invented here.

## Persistence and conformance decision (D05)

Existing accepted constraints remain: R5 `5.0.0` is canonical; official
integrity-pinned definitions are authoritative; `fhir.resources` is replaceable
structural validation; immutable lossless JSON is retained; generation occurs
only in development/CI; projections and indexes are derived and mutations must
be atomic. Do not normalize away accepted JSON merely to simplify a relational
projection. Omission/null, aliases, decimals, ordering, extensions and original
references require explicit round-trip and equality policy with fixtures.

Required additions before a supported profile claim:

- exact official package/archive integrity and dependency closure;
- resource/profile canonical URLs and versions, invariants, required elements,
  Must Support semantics, permitted extensions and normalization rules;
- exact terminology packages, code systems, binding policy, licensed uses and
  validation-availability/failure behavior;
- supported FHIR interactions, search parameters/modifiers and capability rows;
- original/relative/absolute/logical/contained/versioned/unresolved reference
  preservation and authorized resolution rules for the selected workflow;
- generation manifests, database round-trip/rebuild/mismatch/rollback tests,
  official validator version/configuration/results and supported claim wording;
- interoperability and clinical reviewer identity, decision date and evidence.

Until these are selected, retain the bounded current reference policy and reject
unsupported cases. EHRFire must not claim full FHIR/profile conformance from
Pydantic success or metadata-only lock validation. Official artifact integrity
in the current local lock is still unresolved; no new package fetch or clinical
conformance execution is asserted by this milestone.

## Publication and launch decision (D06/D08)

The migration specification classifies component responsibilities and candidate
visibility. Preserve existing Apache-2.0/MIT provenance; approve access-package
license/ownership and required notices before publication. Public extraction,
trademark/package/domain clearance and full-history secret/data review remain
separate from internal development and clinical release.

Name accountable product, clinical-safety, privacy/legal, security, licensing and
release reviewers. Select hosting/residency, production OIDC, workforce lifecycle,
object-store/key custody, broker TLS/queue/failure domains, backup/restore goals,
incident/support/audit-review procedures and third-party contractual terms.
Provider PHI/model calls remain denied; no provider or deployment is selected.

## Completion rule

Each decision must attach its exact scope/version, accountable reviewer,
affirmative approval and evidence. An empty role, draft specification, completed
engineering test or user request to implement a milestone is not substituted
for clinical/legal review. Record outstanding items in `m00-readiness.toml` and
PLAN.md. The original full-scope M00 acceptance cannot close while required
approvals are outstanding, but it is not a prerequisite for the current synthetic
MVP foundation. Deferred tasks stay unchecked rather than receiving fictitious
approvals; reactivate them when a concrete clinical/client scope is selected.
