# Accepted v2 direction and remaining gates

## Accepted product direction

The product owner confirmed EHRFire and the two-backend direction on
14 September 2026. ADRs 0012/0013 supersede conflicting identity/deployment
parts of ADRs 0010/0011; existing clinical, privacy and safety gates remain.

1. Develop EHRFire as backend-only independently packaged Django core/REST
   components and a minimal standalone project, incubated in this private
   monorepo. Private business/policy extensions depend on public contracts;
   frontends are separately packaged/deployed. Preserve existing Apache-2.0/MIT
   notices and independent build/publication boundaries.
2. Use separate EHRFire and Pipeline Django backend compositions/databases.
   Keep Django 6/Python 3.14 as the current baseline and apply ADR 0013's
   evidence-based newest-compatible/pinning policy. No deployment or dependency
   migration has run.
3. Use FHIR R5 `5.0.0` as the first canonical clinical-resource version, with
   no initial R4 or unreleased-v1 compatibility requirement.
4. Keep lossless, immutable FHIR JSON resource history in PostgreSQL and
   generate only selected search and workflow projections.
5. Develop the generic MIT `pydantic-djmodel` package locally from its OSL
   Incubator source and return it upstream after its build-time generator API
   stabilizes.
6. Replace the FastAPI service with a restricted Celery AI worker that has no
   inbound HTTP port and cannot mutate or approve the chart.
7. Deliver and validate a professional React web workflow before mobile
   clinical delivery.
8. Treat OpenEMR, external EHRs, SMART/R4, n8n workflows, mobile/offline
   clinical storage, prescribing, and broader clinical features as later
   separately selected scope.
9. Preserve deny-by-default authorization, tenant isolation, append-only audit,
   minimum-necessary data, explicit clinician review, and provider-PHI denial.
10. Use `EHRFire`/`ehrfire`/`EHRFIRE_` for the target identity while preserving
    attribution and administrative provenance. Current `emrfire` source and
    applied schema names remain until the non-destructive migration is tested.

These decisions permit synthetic foundation implementation. They do not
approve production health data, a clinical pilot, a FHIR conformance claim, an
external model call, or release of incomplete third-party notices.

## Current stage — non-production demonstration MVP

The immediate objective is to recruit physicians/medical collaborators and
investors and discover a concrete client/use case. Build generic infrastructure
and clearly labeled demonstrations using synthetic data only. US-first market
intent is confirmed; California/New York are unselected future candidates and
no nationwide clinical rollout is approved. No named production reviewers or
state-specific policy are needed to start this engineering work.

The decisions below are deferred client/clinical-release gates, not blockers to
package isolation, database/API foundations, separate frontend development,
generic fail-closed interfaces and synthetic testing. They do not waive current
security, privacy or license controls. No real patient data or clinical/model
execution is enabled by demo scope.

## Decisions still required before clinical activation

The product/deployment owner must:

1. Select EHRFire's owning organization and governance, complete
   name/package/domain/trademark clearance, approve the public-release policy,
   and confirm Apache-2.0 plus all third-party notices.
2. Select exact R5 profiles, terminology packages/licenses, supported
   interactions, validation policy, and conformance claims.
3. Identify each operating legal entity and participating clinic plus the
   accountable privacy, security, clinical-safety, licensing, and release
   reviewers.
4. Before clinical launch, select actual client/deployment jurisdictions and
   infrastructure regions within the US-first market direction; complete
   applicable hosting, transfer, residency and contractual reviews. Do not
   invent California/New York or all-US coverage as an engineering default.
5. Select the production identity provider and approve workforce provisioning,
   strong authentication, recovery, termination, and emergency-access policy.
6. Approve purpose-of-use, care-relationship, consent, retention/correction,
   patient-rights, incident, audit-review, and break-glass policies.
7. Choose and approve the first non-AI workflow and its clinical content,
   exclusions, human-factors evidence, restoration behavior, and residual risk.
8. Decide whether the earlier dyspepsia documentation scope remains the first
   AI use case. Model execution requires a separate hazard analysis, evaluation,
   prompt/document attack review, monitoring, rollout, and kill switch.
9. Decide whether any external model provider may receive identifiable health
   data. The default remains no; changing it requires the applicable agreement,
   eligible service/retention configuration, and revised evidence.
10. Approve the production asynchronous topology: RabbitMQ support/version,
    TLS/workload credentials, failure domains, queue/dead-letter/retention
    limits, reconciliation, monitoring, and worker capacity/isolation.

Synthetic generator, repository-kernel, and tenant-isolation work may proceed
without inventing answers to these gates.

## M00 approval packet

`docs/architecture/clinical-scope-gates.md` lists the exact missing workflow,
jurisdiction/access, conformance and release decisions. The technical proposal
is `docs/architecture/authorization-v1.md`; no clinical/legal/security approval
is implied by drafting it. `docs/architecture/m00-readiness.toml` records empty
reviewer/approval fields explicitly. Completing engineering work or requesting
an entire milestone never substitutes for these accountable decisions.
