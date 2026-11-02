# HiPerCare implementation roadmap

**Baseline:** 2026-11-02, local worktree. **Audience:** implementers and GitHub issue authors.

This is the small-PR execution plan for [PLAN.md](PLAN.md), not a replacement
architecture or activation approval. It reconciles the plan with
[implementation status](docs/implementation-status.md), the M01–M10 validation
records, [AGENTS.md](AGENTS.md), and the
[existing frontend prototype](docs/validation/frontend-navigation-prototype.md).
No new runtime acceptance was performed to write this roadmap. Historical suite
counts, missing dependencies and network failures must be rechecked, not copied
into a new issue as current facts.

## Working agreement: one issue, one small PR

- Each numbered leaf below is **1–4 hours of focused engineering**, including
  investigation, implementation, focused tests, documentation and PR preparation.
  Four hours is a sizing ceiling, not a guarantee or a deadline for reviewers.
- At roughly one hour, if the seam, prerequisites or fix remain unknown, stop and
  split the issue. Merge a useful failing-test/reproducer or decision packet only
  if it leaves CI and default behavior safe. Never hide unfinished work behind a
  passing diagnostic or weaken a test to meet the estimate.
- A verification task delivers commands, versions, redacted results and an updated
  evidence record. It does **not** include arbitrarily fixing every failure it
  discovers. File separate ≤4-hour fixes, then rerun the affected verification.
- No bulk "implement the milestone", "fix all tests" or "production ready" issues.
  No unrelated refactors or dependency upgrades in feature PRs. Each PR owns one
  observable behavior, contract, check or evidence artifact.
- All leaf rows start **open**. The checked historical items below are not new
  issues. Completion requires the row's acceptance plus the shared definition of
  done. Update the issue/PR link and evidence together; do not close the parent
  `PLAN.md` task until **all** its applicable residual work and gates are satisfied.
- Suffixes are permanent: `M04-T02.01` belongs to `M04-T02`. Append new suffixes
  when splitting; do not renumber published issues. Dependencies name leaf IDs,
  not entire milestones, to avoid the M04/M07 cross-milestone cycle.
- Do not create issues for every conditional future option now. Create the first
  ready batch, then replenish it. Deferred scope must be selected and resliced
  against actual contracts before it enters the ready queue.

### Shared definition of done

1. The scoped behavior and its failure case have focused tests; API changes also
   cover object/property/tenant authorization, freshness and sanitized errors.
2. Generated contracts/manifests and their drift checks agree. No hand-maintained
   duplicate API types, runtime model generation, private-to-public dependency
   reversal, implicit privilege, model execution or new publication path.
3. Document the exact check, interpreter/tool versions, skips and remaining gates
   in the owning validation record. A mock, SQLite run, screenshot or source file
   cannot stand in for PostgreSQL, broker, official FHIR or browser evidence.
4. Preserve user changes, licenses, retained Django/SQL/migration identities,
   databases, historical evidence and default-denied/default-disabled behavior.
5. Use activated Conda `hipercare`, Poetry and pnpm as specified in AGENTS.md.
   Do not execute legacy uv wrappers, select `.venv`, prune the Conda environment,
   perform automatic migrations or run Docker without a later explicit opt-in.
6. PR description names the leaf ID, source parent, scope/non-goals, evidence and
   remaining gates. Architecture/workflow changes update AGENTS.md or an ADR.

## Baseline disposition and traceability

PLAN §15 has **123 parent tasks**: 24 DONE, 52 IN_PROGRESS, 21 VERIFY,
18 DEFERRED, four BLOCKED and four DECISION. These are the plan's recorded
statuses, not fresh acceptance results. Every parent appears either in the
historical table or as the prefix of a leaf below; some completed source tasks
also have explicitly identified follow-ups. No milestone is declared complete.

| Historical parent tasks — do not recreate                     | Retained evidence / scope                                                                                                                |
| ------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| M00-T01, M00-T02, M00-T03, M00-T09, M00-T10                   | Inventory, pins/provenance, architecture direction, threat/safety records and reconciliation; PLAN §0 and M00 records                    |
| M01-T01, M01-T02, M01-T04, M01-T05, M01-T07, M01-T11, M01-T12 | Source migration, public contracts, deny-only extension, inventory, edge and disposable harness; M01 foundation evidence                 |
| M01-T14, M01-T15                                              | Original bootstrap/Conda safety source; later Poetry decision requires the follow-ups below, not a claim that those scripts are migrated |
| M02-T01, M02-T03, M02-T05, M02-T07, M02-T08, M02-T09          | Generic compiler/CLI/naming/policy/manifest diagnostics; M02 generator evidence                                                          |
| M03-T04, M03-T05                                              | Reference inventory and choice/XHTML diagnostics; M03 hybrid evidence                                                                    |
| M05-T10                                                       | Generated 28-resource support inventory, not 28 accepted resources                                                                       |
| M08-T06                                                       | Deterministic synthetic no-model draft, not an approved model-backed workflow                                                            |

The September plan predates Poetry and the October web changes. Preserve the
source blueprint while using the later decisions: root Poetry composition exists;
legacy bootstrap/check/CI/container/standalone paths still need migration;
the 42-entry frontend prototype already exists and its API proxy is opt-in.
Do not schedule rebuilding that prototype or claim it has backend authority.

### Gates (prerequisites, not four-hour tasks)

`Needs` lists code/evidence dependencies; `Gate` lists additional external
conditions. `-` means none beyond the shared working agreement. Multiple gates
are conjunctive. Preparing a packet does **not** satisfy its approval gate.

| Gate    | Required condition before execution / activation                                                                                        |
| ------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| ENV     | Explicit dependency-resolution/install permission, verified Conda target and required declared tools/dependencies; no automatic install |
| NET     | Permitted access to the exact official artifact/registry; reviewed provenance; never substitute cached diagnostic versions              |
| PG      | Explicit runtime opt-in and disposable PostgreSQL/broker/edge infrastructure as applicable; Docker is currently deferred                |
| BROWSER | Available browser/runtime and permitted local sockets; mock/render tests are not browser evidence                                       |
| ID      | Approved identity/workload trust design and synthetic test issuer/credentials; no chosen production provider implied                    |
| CLIN    | D03–D05 approved use case, profiles and relevant authority/Consent/clinical rules; synthetic engineering does not grant this            |
| OPS     | D08-selected deployment, secrets/storage/TLS/retention design and authorized disposable operational rehearsal                           |
| MODEL   | M08-T11 approval, completed non-AI checkpoint and provider/privacy/evaluation authorization; no real patient data                       |
| RELEASE | D06-selected component, licensing/ownership/history review and explicit approval for the particular external action                     |
| SELECT  | Optional resource, integration, mobile or search scope explicitly chosen; do not implement every candidate by default                   |

Conditional tasks are engineering slices **after** their prerequisites. Decisions,
external review, procurement and waiting have no four-hour completion promise.
Unspecified optional features get a bounded selection/decomposition packet, not
a fictitious four-hour implementation of an entire integration. Those parents
remain open until their selected child backlog and acceptance are delivered.

## Delivery order and visible progress

| Queue                                | Outcome                                                                                 | Start with                                                               |
| ------------------------------------ | --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| 1 — usable local loop                | Safe Poetry diagnosis/checks; clear red/green evidence without Docker                   | M01-T09.01, M01-T14.01, M01-T15.01, then M01-T14.02 and M01-T08.01       |
| 2 — visible synthetic demo           | Browser evidence and targeted UX fixes on the existing prototype, not a replacement UI  | M07-T15.01, M07-T15.02, M07-T16.01, M07-T17.01 when BROWSER is available |
| 3 — accepted reusable packages       | Declared-matrix compiler/client tests and genuine official input provenance             | M02-T02.01, M02-T10.01, M03-T01.01, M06-T07.01 after their gates         |
| 4 — durable backend proof            | Per-invariant PostgreSQL evidence, projections, delivery and revocation                 | M04/M07 PG rows, then M08 recovery; runtime remains opt-in               |
| 5 — authorized synthetic integration | Selected identity seams, snapshot transport and no-model review without chart promotion | M07-T01, M06-T05, M08-T03/T04/T07                                        |
| 6 — selected clinical/release scope  | Approved non-AI workflow first; model, production and publication separate              | CLIN/OPS/MODEL/RELEASE rows only after actual approvals                  |

Keep at most a few ready issues per component. Review completed leaf PRs and demo
their observable change regularly; report verification passes, fixes and
unresolved gates separately. Do not calculate a launch date by summing estimates
for optional or externally gated work.

## Issue fields and labels

Each leaf table uses: `ID`, `PR title`, `Acceptance / focused check`, `h`,
`Component`, `Type`, `Needs`, `Gate`. A comma-separated component list means
contract plus consumer ownership, not permission for unrelated changes.

- Title: `[Mxx-Tyy.nn] <PR title>`.
- Labels: `milestone:mxx`, `component:<Component>`, `type:<Type>`,
  `size:<h>h` and the applicable `area:*` labels below.
- Scope: `scope:synthetic-mvp` for ordinary/generic work; `scope:clinical` for
  CLIN/MODEL, `scope:production` for OPS and `scope:publication` for RELEASE.
  Multiple scope labels are allowed. Use `status:blocked` for an unmet prerequisite,
  `status:deferred` for unselected optional work, `status:ready` only after a
  prerequisite check, then `status:in-progress` while assigned. Use one status.
- A release task's existence is never permission to publish; an area/package
  label is organization metadata, not an authorization decision.

Component labels normalize `@hipercare/web` to `hipercare-web`, for example.
The manifest includes every component in `publication/components.toml`, even if
it has no immediate task. Ownership paths (and suggested areas) include:

| Component                     | Maintained path                                                      | Area              |
| ----------------------------- | -------------------------------------------------------------------- | ----------------- |
| pydantic-djmodel              | `packages/pydantic-djmodel`                                          | backend           |
| ehrfire-core                  | `projects/ehrfire/packages/ehrfire-core`                             | backend           |
| ehrfire-fhir-r5               | `projects/ehrfire/packages/fhir-r5`                                  | backend           |
| ehrfire-api                   | `projects/ehrfire/apps/api`                                          | backend           |
| ehrfire-client                | `projects/ehrfire/packages/client`                                   | backend           |
| ehrfire-client-browser        | `packages/ehrfire-client` (`@ehrfire/client`)                        | frontend          |
| ehrfire-security              | `projects/ehrfire/packages/security`                                 | backend, security |
| ehrfire-access                | `extensions/ehrfire_access`                                          | backend, security |
| hipercare-access-policies     | `extensions/hipercare_access_policies`                               | backend, security |
| hipercare-ehrfire             | `services/ehrfire`                                                   | backend           |
| hipercare-core                | `services/pipeline/api`                                              | backend           |
| hipercare-ai-worker           | `services/pipeline/worker`                                           | backend           |
| pipeline-sdk                  | `packages/pipeline-sdk`                                              | backend           |
| hipercare-operations-kit      | `packages/operations-kit`                                            | tooling           |
| hipercare-web                 | `apps/web`                                                           | frontend          |
| hipercare-mobile              | `apps/mobile`                                                        | mobile            |
| ehrfire-web                   | `apps/ehrfire-web`                                                   | frontend          |
| hipercare-api-client          | `packages/api-client`                                                | frontend          |
| hipercare-contracts           | `packages/contracts`                                                 | backend, frontend |
| hipercare-design-tokens       | `packages/design-tokens`                                             | frontend, mobile  |
| hipercare-test-fixtures       | `packages/test-fixtures`                                             | testing           |
| packages-clinical-terminology | `packages/clinical-terminology`                                      | backend           |
| services-n8n                  | `services/n8n`                                                       | infrastructure    |
| infra                         | `infra`                                                              | infrastructure    |
| scripts                       | `scripts`                                                            | tooling           |
| github                        | `.github`                                                            | tooling           |
| docs                          | `docs`, root planning/decision records                               | documentation     |
| ehrfire-docs                  | `projects/ehrfire` documentation, excluding nested package ownership | documentation     |

```markdown
## Source and scope

ROADMAP leaf: Mxx-Tyy.nn
PLAN parent: Mxx-Tyy
Owning component/path:
Estimate (includes tests/docs): 1–4h
Needs / gate evidence:

## Deliverable

Copy the PR title and bounded acceptance from the roadmap.

## Acceptance

- [ ] Leaf acceptance and negative/failure test pass.
- [ ] Shared definition of done satisfied; exact commands/results attached.
- [ ] Defaults, isolation, retained data and release gates preserved.

## Non-goals

List adjacent work deliberately excluded; link dependent issues.
```

## M00 — decisions and scope packets

These small documentation PRs prepare decisions; none invent a reviewer or close
the deferred parent approval. Existing packets are updated, not recreated.

| ID         | PR title                                               | Acceptance / focused check                                                                                                                  | h   | Component | Type          | Needs      | Gate |
| ---------- | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- | --- | --------- | ------------- | ---------- | ---- |
| M00-T04.01 | Bound one candidate non-AI journey                     | Update clinical-scope packet with actors, resources, exclusions and acceptance questions; leave selection unsigned                          | 3   | docs      | decision      | -          | -    |
| M00-T05.01 | Enumerate unresolved access decisions                  | Map self-access, minors, representatives, sensitive data, amendments and emergency conflicts to reviewer questions; no state rules invented | 3   | docs      | decision      | M00-T04.01 | -    |
| M00-T06.01 | Prepare profile and terminology selection worksheet    | Each proposed resource has version/license/equality/reference evidence fields and explicit unapproved status                                | 3   | docs      | decision      | M00-T04.01 | -    |
| M00-T07.01 | Reconcile authorization specification with v1.1 source | Diff DTOs, obligations, query constraints and Consent gaps against the draft; annotate pending clinical acceptance                          | 4   | docs      | documentation | -          | -    |
| M00-T08.01 | Separate deployment and publication approvals          | Refresh open-decisions links and per-component license/reviewer fields; strict readiness still rejects missing approvals                    | 2   | docs      | decision      | -          | -    |

## M01 — developer loop, isolation and declared-matrix evidence

Existing locks and environments are inspected first. Resolution, review and
installation are separate actions; tests run directly with the active interpreter.
CI/standalone runtimes must not acquire the private Conda guard.

| ID         | PR title                                                | Acceptance / focused check                                                                                                                                           | h   | Component                          | Type           | Needs                 | Gate    |
| ---------- | ------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ---------------------------------- | -------------- | --------------------- | ------- |
| M01-T09.01 | Record current toolchain and lock gaps                  | Read-only versions, Poetry workspace membership and lock-presence report; distinguish historical observations; no install or uv wrapper                              | 2   | scripts                            | verification   | -                     | -       |
| M01-T14.01 | Migrate bootstrap diagnosis to Poetry                   | Replace legacy manager prerequisite checks; fake-tool tests prove read-only default, Python/web separation and no Docker requirement                                 | 4   | scripts                            | implementation | M01-T09.01            | -       |
| M01-T15.01 | Guard the actual Poetry target                          | Before any install require active hipercare, no VIRTUAL_ENV and Poetry path equal to CONDA_PREFIX; mismatch tests prove no mutation                                  | 4   | scripts                            | implementation | M01-T14.01            | -       |
| M01-T14.02 | Separate Poetry lock and install operations             | Explicit lock action; install requires reviewed fresh lock and strict check; reject sync and preserve prepare-env/start semantics in fake-tool tests                 | 4   | scripts                            | implementation | M01-T15.01            | -       |
| M01-T09.02 | Evaluate one dependency matrix resolution               | Use official release metadata and Poetry lock in the approved environment; review one lock diff or record exact conflict; no install/downgrade shortcut              | 4   | scripts                            | verification   | M01-T14.02            | ENV+NET |
| M01-T09.03 | Verify non-pruning Conda installation                   | After lock review run strict check and ordinary Poetry install; record selected target and missing/conflicting packages without claiming clean standalone acceptance | 3   | scripts                            | verification   | M01-T09.02            | ENV+NET |
| M01-T08.01 | Remove uv from local check entry points                 | Migrate check/check-local to active-interpreter commands and preserve component flags; fake invocations cannot create/select venv or install                         | 4   | scripts                            | implementation | M01-T15.01            | -       |
| M01-T08.02 | Migrate OpenAPI check/export wrappers                   | Direct interpreter/schema generation keeps generated byte contracts; command tests prove no dependency synchronization                                               | 3   | scripts                            | implementation | M01-T08.01            | -       |
| M01-T08.03 | Add a Poetry CI dependency job                          | One isolated CI job validates reviewed lock and no private-index dependency; no local Conda guard or publication permission added                                    | 4   | github                             | implementation | M01-T09.03            | -       |
| M01-T08.04 | Preserve isolation checks in migrated CI                | Import, publication, extraction and generator-check commands remain wired; test job command list without running legacy wrappers                                     | 3   | github                             | test           | M01-T08.03            | -       |
| M01-T08.05 | Migrate generic standalone build runner                 | Converter runner uses declared PEP 517 inputs and approved Poetry-managed build tooling, not uv; fake-run tests retain ambient-target refusal                        | 4   | pydantic-djmodel                   | implementation | M01-T08.01            | -       |
| M01-T08.06 | Migrate EHRFire standalone runner                       | Preserve public-only copies, declared dependencies and no-private-service checks without uv; no execution of builds in this PR                                       | 4   | scripts                            | implementation | M01-T08.05            | -       |
| M01-T09.04 | Migrate one backend image dependency recipe             | Update shared Python install pattern and one representative Dockerfile to reviewed locked inputs; static tests, no image build                                       | 4   | infra                              | implementation | M01-T09.03            | -       |
| M01-T09.05 | Apply reviewed image pattern to remaining Python images | Keep per-service package closure and worker isolation; inspect diffs and static checks, leave build acceptance open                                                  | 3   | infra                              | implementation | M01-T09.04            | -       |
| M01-T03.01 | Verify public core/reference installed packages         | Run clean isolated public wheel/import checks using migrated runner; record dependency closure and absence of frontend/private imports                               | 4   | ehrfire-api                        | verification   | M01-T08.06            | ENV+NET |
| M01-T03.02 | Verify private composition installed packages           | Validate both compositions' settings/imports and distinct configured DB/session identities; not live credential-isolation evidence                                   | 3   | hipercare-ehrfire,hipercare-core   | verification   | M01-T09.03            | ENV     |
| M01-T03.03 | Prove cross-database credential denial                  | Two disposable databases, separate non-superuser runtime roles; wrong-service credentials fail and normal queries succeed                                            | 4   | infra                              | verification   | M01-T03.02            | PG      |
| M01-T06.01 | Verify deny-by-default on declared dependencies         | Run backend-removal, malformed-backend, forged-context and direct-repository bypass tests; record skips separately                                                   | 3   | ehrfire-core                       | verification   | M01-T09.03            | ENV     |
| M01-T10.01 | Recheck all five Compose render profiles                | Offline render/isolation evidence retains distinct databases, queues and private networks; Docker command use waits for opt-in                                       | 2   | infra                              | verification   | M01-T09.05            | PG      |
| M01-T10.02 | Prove broker/worker network and credential limits       | One disposable profile denies foreign vhost/queue and chart-DB access while identifier-only delivery succeeds                                                        | 4   | infra                              | verification   | M01-T10.01            | PG      |
| M01-T13.01 | Capture EHRFire and extension declared-matrix results   | Run maintained API/access/composition suites and migration drift; evidence only, split any failure fixes                                                             | 4   | ehrfire-api,ehrfire-access         | verification   | M01-T09.03            | ENV     |
| M01-T13.02 | Capture Pipeline and worker declared-matrix results     | API/worker/SDK suites and migration/schema drift results with actual versions; no broker-health inference                                                            | 4   | hipercare-core,hipercare-ai-worker | verification   | M01-T09.03            | ENV     |
| M01-T13.03 | Capture frontend workspace checks                       | Pinned pnpm lint/typecheck/test/build run separately; record precise failing projects rather than a blanket pass                                                     | 3   | hipercare-web                      | verification   | M01-T09.01            | ENV     |
| M01-T13.04 | Verify edge routes and independent health               | Disposable APIs: distinct session/CSRF boundaries, /api versus /fhir routing and denied /internal; record real HTTP checks                                           | 4   | infra                              | verification   | M01-T03.03,M01-T10.02 | PG      |
| M01-T13.05 | Rehearse additive retained-identity migration           | Copy synthetic old-schema fixture into disposable DB; migrate and assert IDs/history/content types preserved; never touch retained data                              | 4   | ehrfire-api                        | verification   | M01-T03.03            | PG      |

## M02 — generic compiler acceptance, not a rewrite

| ID         | PR title                                    | Acceptance / focused check                                                                                                           | h   | Component        | Type         | Needs                 | Gate    |
| ---------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | --- | ---------------- | ------------ | --------------------- | ------- |
| M02-T02.01 | Verify IR categories on the declared matrix | Execute recursive/alias/nullable/union/core-schema fingerprint tests; unsupported nodes retain field diagnostics                     | 3   | pydantic-djmodel | verification | M01-T09.03            | ENV     |
| M02-T04.01 | Verify generated scalars and constraints    | Declared-matrix enum/literal/Decimal/default/owned/list tests and generated Django checks pass; do not execute source factories      | 3   | pydantic-djmodel | verification | M02-T02.01            | ENV     |
| M02-T04.02 | Verify native database constraint behavior  | Disposable PostgreSQL ordinal/choice/precision constraint cases; record differences from SQLite and separate fixes                   | 3   | pydantic-djmodel | verification | M02-T04.01            | PG      |
| M02-T06.01 | Verify create/reconstruct preservation      | Persisted alias/omission/null/order/typed-value round trips and hostile tagged-value rejection on declared libraries                 | 3   | pydantic-djmodel | verification | M02-T04.01            | ENV     |
| M02-T10.01 | Run property tests without silent skips     | Explicit Hypothesis availability check plus bounded deterministic seeds; record failures/seeds, no all-failure repair bundled        | 4   | pydantic-djmodel | verification | M02-T06.01            | ENV     |
| M02-T10.02 | Verify isolated wheel and sdist             | Build/install one converter release candidate with only declared public dependencies; CLI/golden/determinism checks and notices pass | 4   | pydantic-djmodel | verification | M01-T08.05,M02-T10.01 | ENV+NET |

## M03 — trustworthy R5 inputs and lossless projections

| ID         | PR title                                          | Acceptance / focused check                                                                                                                              | h   | Component       | Type           | Needs                 | Gate    |
| ---------- | ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | --------------- | -------------- | --------------------- | ------- |
| M03-T01.01 | Acquire and review official R5 archive evidence   | Verify actual 5.0.0 bytes, independent digest and package/StructureDefinition metadata; update lock only with genuine evidence                          | 4   | ehrfire-fhir-r5 | verification   | -                     | NET     |
| M03-T01.02 | Verify the exact Python FHIR artifact             | Record declared release metadata/hash/license and installed model-file identities; reject R4/R4B/STU3 drift                                             | 3   | ehrfire-fhir-r5 | verification   | M01-T09.03            | ENV+NET |
| M03-T02.01 | Reconcile hybrid mapping inventory                | Compare selected/residual paths and source fingerprints with accepted artifacts; each exclusion has an explicit preservation policy                     | 4   | ehrfire-fhir-r5 | verification   | M03-T01.01,M03-T01.02 | ENV     |
| M03-T03.01 | Verify Patient wire-fidelity round trips          | Declared-input alias/extension/partial-date/omission/contained fixtures persist and reconstruct exact selected/residual JSON                            | 3   | ehrfire-fhir-r5 | verification   | M03-T02.01,M02-T06.01 | ENV     |
| M03-T03.02 | Verify Observation numeric and primitive fidelity | Decimal lexemes, offsets, extension-only choices and aligned primitive arrays survive persisted round trips; retain trailing-zero fixture bytes         | 3   | ehrfire-fhir-r5 | verification   | M03-T02.01,M02-T06.01 | ENV     |
| M03-T06.01 | Regenerate accepted-input static artifacts        | Repeat generation yields identical Patient/Observation models/manifests; actual tool/hash provenance recorded; apps remain uninstalled                  | 4   | ehrfire-fhir-r5 | implementation | M03-T03.01,M03-T03.02 | ENV     |
| M03-T07.01 | Add bounded official-example validator evidence   | Select one official Patient and one Observation example, record pinned validator invocation and positive/negative results; no blanket conformance claim | 4   | ehrfire-fhir-r5 | test           | M03-T06.01            | ENV+NET |
| M03-T07.02 | Verify projection tests on PostgreSQL             | Run generated checks/migrations and hostile/lossless round trips in disposable PostgreSQL; no diagnostic fallback                                       | 3   | ehrfire-fhir-r5 | verification   | M03-T06.01            | PG      |
| M03-T08.01 | Exercise retained projection-schema upgrade       | One synthetic previous-manifest fixture and additive migration preserve JSON/history; review generated rename proposal rather than auto-applying it     | 4   | ehrfire-fhir-r5 | test           | M03-T06.01            | ENV     |
| M03-T08.02 | Verify equivalence rejection on accepted inputs   | Tampered projection, reference inventory, tenant and source-version cases roll back; attach accepted-input evidence                                     | 3   | ehrfire-fhir-r5 | verification   | M03-T07.02,M03-T08.01 | PG      |

## M04 — persistence, stewardship and durable events

| ID         | PR title                                                | Acceptance / focused check                                                                                                                                  | h   | Component                | Type           | Needs                 | Gate        |
| ---------- | ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ------------------------ | -------------- | --------------------- | ----------- |
| M04-T01.01 | Verify monotonic version and pointer guards             | PostgreSQL direct UPDATE/DELETE/invalid pointer/duplicate-version attempts fail under runtime role; legal append succeeds                                   | 3   | ehrfire-core             | verification   | M01-T03.03            | PG          |
| M04-T02.01 | Verify create replay and update races                   | Two-connection create/idempotency and stale-ETag races yield one legal result and intact history; record deferred-commit outcomes                           | 4   | ehrfire-core             | verification   | M04-T01.01            | PG          |
| M04-T02.02 | Verify delete/history fault boundaries                  | Content-free tombstones and retained-history reads survive injected mutation-step failures with no partial audit/outbox                                     | 3   | ehrfire-core             | verification   | M04-T01.01            | PG          |
| M04-T03.01 | Specify assessed stewardship evidence fields            | Separate asserted subject/source from verified author/custodian/authority; document missing/unknown semantics and one versioned contract diff               | 3   | ehrfire-core             | design         | M00-T07.01            | -           |
| M04-T03.02 | Persist one approved stewardship envelope               | Add explicit verified source/author/custodian references and additive migration; negative tests reject unsupported assertions, preserve historical unknowns | 4   | ehrfire-core             | implementation | M04-T03.01            | CLIN        |
| M04-T03.03 | Index approved retention/hold authority references      | Add one version-bound index and query test without enforcing invented legal retention periods or rewriting old versions                                     | 4   | ehrfire-core             | implementation | M04-T03.02            | CLIN        |
| M04-T04.01 | Verify transactional authorization freshness            | PostgreSQL membership/decision change before commit denies mutation; runtime-role checks cannot bypass repository invariants                                | 4   | ehrfire-core             | verification   | M01-T06.01,M04-T01.01 | PG          |
| M04-T05.01 | Integrate accepted Patient projection atomically        | Opt-in test composition writes Patient JSON/projection/reference/audit/outbox in one transaction; faults roll all back; normal defaults stay off            | 4   | ehrfire-core             | implementation | M03-T08.02,M04-T04.01 | PG          |
| M04-T05.02 | Integrate accepted Observation projection atomically    | Extend the same bridge to Observation; version/equivalence/fault tests pass without alternate storage authority                                             | 4   | ehrfire-core             | implementation | M04-T05.01            | PG          |
| M04-T05.03 | Verify profile and terminology precommit failures       | Expired or changed validation evidence aborts projection plus JSON/audit/outbox together in PostgreSQL                                                      | 3   | ehrfire-core             | test           | M04-T05.02,M05-T05.02 | PG+CLIN     |
| M04-T06.01 | Verify reference-target delete race                     | Concurrent source write versus target tombstone cannot leave an unauthorized/dangling active reference, including unindexed legacy sources                  | 4   | ehrfire-core             | verification   | M04-T02.01            | PG          |
| M04-T07.01 | Specify one search extraction revision                  | Document current exact-date/token/reference limitations versus selected SearchParameters; unsupported semantics remain rejected                             | 3   | ehrfire-fhir-r5          | design         | M03-T01.01            | -           |
| M04-T07.02 | Rehearse current-index revision upgrade                 | Synthetic old/new index fixture, authorized ETag-bound rebuild and rollback prove no change to immutable source/history                                     | 4   | ehrfire-core             | test           | M04-T07.01,M04-T01.01 | PG          |
| M04-T08.01 | Verify audit/evidence database guards                   | Runtime and migration roles exercise append-only/deferred evidence guards separately; checker reports missing privileges/triggers accurately                | 4   | ehrfire-core             | verification   | M04-T01.01            | PG          |
| M04-T08.02 | Define independent audit checkpoint contract            | Versioned tenant/hash/high-water receipt with tamper/replay tests; no WORM/signature or retention claim without an operator system                          | 4   | ehrfire-core             | implementation | -                     | -           |
| M04-T08.03 | Rehearse independent checkpoint verification            | One selected disposable checkpoint store detects altered/missing suffixes after restart; record key/retention limitations                                   | 4   | hipercare-operations-kit | verification   | M04-T08.02            | OPS+PG      |
| M04-T08.04 | Map one authorized Provenance read                      | Version-bound read-only mapper and actor/property denial tests; no public export enabled by default                                                         | 4   | ehrfire-api              | implementation | M04-T03.02,M07-T12.02 | CLIN        |
| M04-T08.05 | Map one authorized AuditEvent read                      | Minimal supported fields, pagination and disclosure tests; never expose raw audit payloads or enable bulk export                                            | 4   | ehrfire-api              | implementation | M07-T12.02            | CLIN        |
| M04-T09.01 | Define one EncounterClosed event revision               | Emit only on the approved encounter transition; generated schema/compatibility tests retain identifier-only payload                                         | 3   | ehrfire-core             | implementation | M05-T07.02            | CLIN        |
| M04-T09.02 | Define one DiagnosticResultAvailable event revision     | Implement one selected diagnostic transition's emission and replay test; do not infer clinical finality from arbitrary status text                          | 3   | ehrfire-core             | implementation | M09-T01.01            | CLIN+SELECT |
| M04-T09.03 | Define ConsentChanged event revision                    | Canonical Consent revision and event commit together; duplicate/rollback tests and generated schema agree                                                   | 3   | ehrfire-core             | implementation | M07-T07.02            | CLIN        |
| M04-T10.01 | Select synthetic delivery transport contract            | ADR compares bounded polling transports, peer identity, tenant binding, timeout/receipt behavior; no production provider chosen                             | 3   | docs                     | design         | -                     | -           |
| M04-T10.02 | Implement one injected transport adapter                | Fake-peer tests cover peer/tenant binding, timeout, bounded retries and no payload leakage; defaults remain disconnected                                    | 4   | ehrfire-core             | implementation | M04-T10.01            | ID          |
| M04-T10.03 | Bind operator retry to verified administrative identity | One approved identity adapter supplies actor evidence; mismatched tenant/revoked actor tests deny; no untrusted CLI actor forwarding                        | 4   | ehrfire-core             | implementation | M07-T01.02            | ID          |
| M04-T10.04 | Verify retry episode and lease races                    | PostgreSQL stale/reset/replay/concurrent claim tests preserve immutable original-actor receipts and one current lease                                       | 4   | ehrfire-core             | verification   | M04-T01.01            | PG          |
| M04-T10.05 | Add disposable delivery supervision probe               | One opt-in process/health/alert test reports dead-letter and lag without identifiers; no inferred exactly-once delivery                                     | 4   | infra                    | test           | M04-T10.02            | PG+ID       |
| M04-T11.01 | Rehearse publisher crash and lost acknowledgment        | Kill disposable publisher before/after send; reclaim lease and deduplicate consumer receipt with real process/transport evidence                            | 4   | ehrfire-core             | verification   | M04-T10.05            | PG+ID       |
| M04-T11.02 | Rehearse projection rebuild after disposable restore    | Rebuild accepted projections from immutable JSON; compare hashes/current pointers and reject policy mismatch                                                | 4   | ehrfire-core             | verification   | M04-T05.02,M09-T08.02 | PG+OPS      |

## M05 — selected resources, validation and non-AI actions

Resource slices reuse the existing repository/generator interfaces. They do not
promise whole-resource conformance in four hours. A new complex mapping, profile
rule or search parameter becomes its own follow-up before the resource's support
row can pass. REST activation stays gated even when synthetic repository tests
pass. Only the client-selected subset is queued.

| ID         | PR title                                             | Acceptance / focused check                                                                                                                                          | h   | Component                     | Type           | Needs                 | Gate        |
| ---------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ----------------------------- | -------------- | --------------------- | ----------- |
| M05-T01.01 | Verify Patient/Observation integrated matrix rows    | Run accepted projection, repository and validation evidence cases; support matrix reports exact passing dimensions and open clinical gates                          | 3   | ehrfire-fhir-r5               | verification   | M04-T05.02            | PG          |
| M05-T01.02 | Add bounded Encounter mapping policy                 | Selected fields/residual inventory, static generation and one exact round trip reuse accepted hybrid conventions; no runtime generation                             | 4   | ehrfire-fhir-r5               | implementation | M03-T06.01            | ENV         |
| M05-T01.03 | Integrate Encounter projection bridge                | Authorized test transaction writes accepted projection with JSON/audit/outbox; injected failure rolls back; no new REST enablement                                  | 4   | ehrfire-core                  | implementation | M05-T01.02,M04-T05.02 | PG          |
| M05-T02.01 | Add bounded RelatedPerson mapping                    | One selected base-profile mapping, explicit residuals and round-trip fixture; generation alone supplies no representative authority                                 | 4   | ehrfire-fhir-r5               | implementation | M03-T06.01            | ENV         |
| M05-T02.02 | Add bounded Practitioner mapping                     | Static mapping plus exact fixture and generated constraints; no workforce proofing inferred                                                                         | 4   | ehrfire-fhir-r5               | implementation | M03-T06.01            | ENV         |
| M05-T02.03 | Add bounded PractitionerRole mapping                 | Static mapping plus referenced-role fixture; reference/tenant checks remain repository-owned                                                                        | 4   | ehrfire-fhir-r5               | implementation | M05-T02.02            | ENV         |
| M05-T02.04 | Add bounded Organization mapping                     | Static mapping plus exact fixture; no organization-wide grant inferred from containment                                                                             | 4   | ehrfire-fhir-r5               | implementation | M03-T06.01            | ENV         |
| M05-T02.05 | Add bounded Location mapping                         | Static mapping plus exact fixture; accepted residual policy preserves unselected fields                                                                             | 4   | ehrfire-fhir-r5               | implementation | M03-T06.01            | ENV         |
| M05-T02.06 | Integrate RelatedPerson projection                   | Existing bridge plus rollback/tenant/version test; default route remains disabled                                                                                   | 3   | ehrfire-core                  | implementation | M05-T02.01,M04-T05.02 | PG          |
| M05-T02.07 | Integrate Practitioner projection                    | Existing bridge plus rollback/tenant/version test; support matrix records evidence                                                                                  | 3   | ehrfire-core                  | implementation | M05-T02.02,M04-T05.02 | PG          |
| M05-T02.08 | Integrate PractitionerRole projection                | Existing bridge plus authorized referenced-version/fault test; no inferred role privileges                                                                          | 3   | ehrfire-core                  | implementation | M05-T02.03,M04-T05.02 | PG          |
| M05-T02.09 | Integrate Organization projection                    | Existing bridge plus rollback/version test; cross-tenant references deny                                                                                            | 3   | ehrfire-core                  | implementation | M05-T02.04,M04-T05.02 | PG          |
| M05-T02.10 | Integrate Location projection                        | Existing bridge plus rollback/version test and no private imports                                                                                                   | 3   | ehrfire-core                  | implementation | M05-T02.05,M04-T05.02 | PG          |
| M05-T02.11 | Add selected RelatedPerson REST contract             | Reuse repository handlers, generated metadata and object/property/tenant negative tests; only approved opt-in composition exposes it                                | 4   | ehrfire-api                   | implementation | M05-T02.06,M07-T04.01 | CLIN        |
| M05-T02.12 | Add selected Practitioner REST contract              | Same bounded CRUD/history/search handler pattern with approved field policy and generated contract checks                                                           | 4   | ehrfire-api                   | implementation | M05-T02.07,M07-T04.01 | CLIN        |
| M05-T02.13 | Add selected PractitionerRole REST contract          | Handler/matrix changes with role/reference disclosure denial and stale ETag tests                                                                                   | 4   | ehrfire-api                   | implementation | M05-T02.08,M07-T04.01 | CLIN        |
| M05-T02.14 | Add selected Organization REST contract              | Handler/matrix changes with explicit tenant/field ceiling; no implicit access to organization members                                                               | 4   | ehrfire-api                   | implementation | M05-T02.09,M07-T04.01 | CLIN        |
| M05-T02.15 | Add selected Location REST contract                  | Handler/matrix changes and unauthorized reference/search denial; default-off regression remains                                                                     | 4   | ehrfire-api                   | implementation | M05-T02.10,M07-T04.01 | CLIN        |
| M05-T03.01 | Bound selected encounter-resource gaps               | For the six offline candidates, record selected versus omitted resources and one mapping/search/profile checklist per selected type                                 | 3   | docs                          | design         | M00-T04.01            | CLIN+SELECT |
| M05-T03.02 | Add selected Appointment repository support          | Reuse authorized JSON lifecycle; positive/negative version/replay/tombstone/audit tests; REST stays off                                                             | 4   | ehrfire-core                  | implementation | M05-T03.01            | CLIN+SELECT |
| M05-T03.03 | Add selected EpisodeOfCare repository support        | One registered type and bounded relationship policy with lifecycle/tenant tests; no new workflow authority                                                          | 4   | ehrfire-core                  | implementation | M05-T03.01            | CLIN+SELECT |
| M05-T03.04 | Add selected Condition repository support            | One registered type, approved profile binding and lifecycle/negative tests; REST stays off                                                                          | 4   | ehrfire-core                  | implementation | M05-T03.01            | CLIN+SELECT |
| M05-T03.05 | Add selected AllergyIntolerance repository support   | One registered type and approved validation binding with replay/tenant tests; no clinical decision logic                                                            | 4   | ehrfire-core                  | implementation | M05-T03.01            | CLIN+SELECT |
| M05-T03.06 | Add selected Procedure repository support            | One registered type and approved reference bindings with atomic lifecycle tests                                                                                     | 4   | ehrfire-core                  | implementation | M05-T03.01            | CLIN+SELECT |
| M05-T03.07 | Add selected DocumentReference metadata repository   | Authorized metadata/version lifecycle only; binary URLs/content and upload remain denied                                                                            | 4   | ehrfire-core                  | implementation | M05-T03.01            | CLIN+SELECT |
| M05-T03.08 | Add Appointment read/search contract                 | One approved search parameter plus read/history handlers and negative authorization tests; other interactions stay explicitly unsupported                           | 4   | ehrfire-api                   | implementation | M05-T03.02,M07-T04.01 | CLIN+SELECT |
| M05-T03.09 | Add EpisodeOfCare read/search contract               | One approved search parameter plus bounded handlers and generated metadata/denial tests                                                                             | 4   | ehrfire-api                   | implementation | M05-T03.03,M07-T04.01 | CLIN+SELECT |
| M05-T03.10 | Add Condition read/search contract                   | One approved search parameter with tenant/patient/property-filter and history tests                                                                                 | 4   | ehrfire-api                   | implementation | M05-T03.04,M07-T04.01 | CLIN+SELECT |
| M05-T03.11 | Add AllergyIntolerance read/search contract          | Bounded parameter/handlers and authorized-result filtering tests; no medication advice feature                                                                      | 4   | ehrfire-api                   | implementation | M05-T03.05,M07-T04.01 | CLIN+SELECT |
| M05-T03.12 | Add Procedure read/search contract                   | Bounded parameter/handlers plus reference disclosure, paging and version tests                                                                                      | 4   | ehrfire-api                   | implementation | M05-T03.06,M07-T04.01 | CLIN+SELECT |
| M05-T03.13 | Add DocumentReference metadata read/search           | Bounded metadata only; binary traversal remains denied and response never leaks object-store coordinates                                                            | 4   | ehrfire-api                   | implementation | M05-T03.07,M07-T04.01 | CLIN+SELECT |
| M05-T03.14 | Expand selected resource matrix into residual issues | Record unimplemented generation, write interactions and conformance per selected resource; create separate ≤4h leaf specifications, never mark full support         | 3   | docs                          | design         | M05-T03.01            | CLIN+SELECT |
| M05-T04.01 | Load one pinned official IG manifest                 | Validate package identity/hash/dependency metadata using hostile and synthetic archives; no arbitrary fetch/execution or claim of FHIRPath support                  | 4   | ehrfire-fhir-r5               | implementation | M03-T01.01            | -           |
| M05-T04.02 | Adapt one selected profile invariant                 | Use an approved validator interface for one FHIRPath invariant; valid/invalid/unsupported tests fail closed                                                         | 4   | ehrfire-fhir-r5               | implementation | M05-T04.01            | CLIN+ENV    |
| M05-T04.03 | Adapt one selected slicing rule                      | One profile's slice/cardinality/extension cases pass with explicit unsupported cases; no general IG-validator claim                                                 | 4   | ehrfire-fhir-r5               | implementation | M05-T04.02            | CLIN+ENV    |
| M05-T04.04 | Enforce tenant-selected profile revision             | Composition-selected exact profile applies to root/contained writes; cross-tenant/unknown/conflicting overlay tests deny                                            | 4   | ehrfire-fhir-r5               | implementation | M05-T04.01            | CLIN        |
| M05-T05.01 | Select terminology adapter and licensed inputs       | Version/hash/license/provider worksheet for one approved ValueSet; no bundled licensed content or assumed provider approval                                         | 3   | packages-clinical-terminology | decision       | M00-T06.01            | CLIN        |
| M05-T05.02 | Implement one terminology validation adapter         | Injected transport validates one binding and issues request-bound expiring receipts; timeout/wrong-version/stale negative tests                                     | 4   | packages-clinical-terminology | implementation | M05-T05.01            | CLIN        |
| M05-T05.03 | Verify selected binding against real approved inputs | One positive/negative code set and precommit-expiry case, with exact artifact evidence; retain original code/display/text                                           | 3   | ehrfire-fhir-r5               | verification   | M05-T05.02            | CLIN+NET    |
| M05-T06.01 | Map one approved patient-compartment rule            | Version-bound subject/reference policy for one selected resource; hidden/wrong-patient targets deny, native assertions alone grant nothing                          | 4   | ehrfire-access                | implementation | M07-T03.01            | CLIN        |
| M05-T06.02 | Bind native role assertions to verified links        | One extension-owned link resolver intersects proofed identity and current role; revoked/mismatched source evidence denies                                           | 4   | ehrfire-access                | implementation | M07-T01.02,M05-T06.01 | CLIN+ID     |
| M05-T07.01 | Persist patient contribution requests separately     | Versioned request contract and immutable record; cannot update clinician history; actor/property/tenant tests                                                       | 4   | ehrfire-core                  | implementation | M07-T10.01            | CLIN        |
| M05-T07.02 | Implement one clinician finalization transition      | Approved draft-to-final action binds actor/version/attestation; stale or unauthorized calls deny and audit commits atomically                                       | 4   | ehrfire-core                  | implementation | M07-T10.01,M04-T03.02 | CLIN        |
| M05-T07.03 | Implement amendment/disagreement request transition  | Request references immutable prior version, not overwrite; one approve/reject decision path with stale/idempotency tests                                            | 4   | ehrfire-core                  | implementation | M05-T07.01,M05-T07.02 | CLIN        |
| M05-T07.04 | Implement one approved archive/restore transition    | Explicit action, hold checks and new audit/version evidence; never delete historical content as rollback                                                            | 4   | ehrfire-core                  | implementation | M05-T07.02,M04-T03.03 | CLIN        |
| M05-T08.01 | Define encrypted attachment reference contract       | Bounded size/hash/type/state and authorized server-mediated transfer design; no direct browser/object-store route                                                   | 3   | ehrfire-core                  | design         | M05-T03.07            | CLIN+OPS    |
| M05-T08.02 | Implement quarantined upload adapter                 | One injected storage/scanning adapter with size/hash/failed-scan tests; encrypted reference only, inaccessible until approved scan state                            | 4   | hipercare-ehrfire             | implementation | M05-T08.01            | CLIN+OPS    |
| M05-T08.03 | Implement authorized attachment download             | Backend rechecks current record/property policy and quarantine state; cross-tenant/revoked/range-limit tests, no public signed URL                                  | 4   | ehrfire-api                   | implementation | M05-T08.02,M07-T04.01 | CLIN+OPS    |
| M05-T08.04 | Verify attachment audit and hold behavior            | Disposable upload/download/retention-denial cases with minimal logs and retained immutable references                                                               | 3   | hipercare-ehrfire             | verification   | M05-T08.03            | CLIN+OPS+PG |
| M05-T09.01 | Verify read-only inspection on declared matrix       | Read/vread/history metadata and audit tests deny hidden fields; zero-chart-query support command remains zero-query                                                 | 2   | ehrfire-core                  | verification   | M01-T09.03            | ENV         |
| M05-T09.02 | Add verified operator inspection binding             | Reuse approved administrative identity adapter; no actor impersonation or editable Django chart admin; negative identity tests                                      | 4   | hipercare-ehrfire             | implementation | M04-T10.03            | ID          |
| M05-T09.03 | Add one read-only inspection panel                   | Generated metadata client renders one authorized version/evidence view with denied/loading/stale tests; no raw payload, actor impersonation or editable chart admin | 4   | hipercare-web                 | implementation | M05-T09.02,M06-T07.03 | CLIN+ID     |

## M06 — API semantics, snapshots and independent clients

| ID         | PR title                                          | Acceptance / focused check                                                                                                                         | h   | Component                           | Type           | Needs                 | Gate         |
| ---------- | ------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ----------------------------------- | -------------- | --------------------- | ------------ |
| M06-T01.01 | Verify advertised capabilities against routes     | Test original types, disabled experiments, slash aliases and engine provenance; support metadata cannot advertise unaccepted interactions          | 3   | ehrfire-api                         | test           | -                     | -            |
| M06-T01.02 | Verify selected deployment capability output      | Approved origin/profile metadata and one pinned official validator run; bounded claims only                                                        | 3   | ehrfire-api                         | verification   | M06-T01.01,M05-T04.04 | CLIN+OPS+NET |
| M06-T02.01 | Verify HTTP lifecycle and OperationOutcome cases  | Declared-matrix media/metadata/replay/CSRF/errors; exact 412 versus 409 and original JSON preservation evidence                                    | 3   | ehrfire-api                         | verification   | M01-T09.03            | ENV          |
| M06-T02.02 | Verify concurrent HTTP preconditions              | Disposable concurrent If-Match/create tests prove response and committed versions agree; no partial history                                        | 3   | ehrfire-api                         | verification   | M04-T02.01,M06-T02.01 | PG           |
| M06-T03.01 | Audit cursor and error disclosure boundaries      | Add missing wrong-tenant/purpose/stale-page and sanitized logging tests; body-only search, limits and no-store preserved                           | 4   | ehrfire-api                         | test           | -                     | -            |
| M06-T03.02 | Specify selected standard paging compatibility    | Document explicit difference from custom cursor; select one standard behavior and decompose it before coding, no unsupported conformance claim     | 2   | docs                                | design         | M06-T03.01            | CLIN+SELECT  |
| M06-T04.01 | Verify Bundle atomicity on PostgreSQL             | Per-entry/final authorization and URN dependency rollback tests on disposable DB; disabled default and unsupported operations remain               | 4   | ehrfire-api                         | verification   | M04-T04.01            | PG           |
| M06-T04.02 | Define whole-Bundle replay boundary               | Versioned request hash/receipt contract and replay/conflict tests; distinguish existing per-create receipts from group idempotency                 | 3   | ehrfire-core                        | design         | -                     | -            |
| M06-T04.03 | Persist opt-in Bundle replay receipts             | Atomic group receipt with changed-body/cross-tenant/retry tests; no overwrite of committed results or full FHIR transaction claim                  | 4   | ehrfire-core                        | implementation | M06-T04.02,M06-T04.01 | PG           |
| M06-T05.01 | Define workload delegation verifier interface     | Exact issuer/audience/tenant/user/purpose/expiry binding; forged/unknown token cases fail; no browser-session fallback                             | 3   | ehrfire-api                         | design         | M07-T01.01            | ID           |
| M06-T05.02 | Implement one selected workload verifier          | Synthetic issuer fixtures cover wrong audience/tenant, expiry and revoked delegation; no secrets committed and default remains unselected          | 4   | hipercare-ehrfire                   | implementation | M06-T05.01            | ID           |
| M06-T05.03 | Verify minimum-necessary snapshot selection       | One approved patient/encounter/category/property policy with exact versions/hashes, hidden-resource and final-revocation tests                     | 4   | ehrfire-core                        | test           | M06-T05.02,M05-T06.01 | CLIN+ID      |
| M06-T06.01 | Extend generated grant contracts for one endpoint | Match approved request/response/error fields, regenerate Python/TS and add drift/unknown-property tests; design-only endpoints remain unadvertised | 3   | ehrfire-api                         | implementation | M07-T06.01            | CLIN+ID      |
| M06-T06.02 | Extend generated amendment contracts              | One request/decision endpoint's DTOs and error limits mirror domain service, with generated consumer test                                          | 3   | ehrfire-api                         | implementation | M05-T07.03            | CLIN         |
| M06-T06.03 | Extend generated transparency/proposal contracts  | Reconcile existing design-only schemas against approved service contracts; generate only selected operations and reject unknown fields             | 3   | ehrfire-api                         | implementation | M07-T12.02,M08-T08.01 | CLIN         |
| M06-T07.01 | Verify Python client without Django               | Isolated install/transport tests validate actual synthetic responses and dependency closure; no chart ORM/private imports                          | 3   | ehrfire-client                      | verification   | M01-T08.06            | ENV+NET      |
| M06-T07.02 | Verify browser client standalone                  | Pinned Node/pnpm typecheck/build/transport tests from allowlisted copy; no private parent config or service                                        | 3   | ehrfire-client-browser              | verification   | M01-T09.01            | ENV+NET      |
| M06-T07.03 | Verify generated client consumer contracts        | Web and Pipeline tests consume generated DTOs and exact response fixtures; no duplicate hand-authored types or live transport implied              | 3   | hipercare-api-client,hipercare-core | verification   | M06-T07.01,M06-T07.02 | ENV          |
| M06-T08.01 | Verify official bounded API examples              | Pinned validator checks one CapabilityStatement, OperationOutcome and supported Bundle example; record unsupported semantics/profile gates         | 4   | ehrfire-api                         | verification   | M03-T07.01,M06-T02.01 | ENV+NET      |
| M06-T08.02 | Verify grouped policy-revocation races            | PostgreSQL Bundle/snapshot final check races deny stale authority and leave no partial group state                                                 | 4   | ehrfire-api                         | verification   | M06-T04.01,M07-T08.01 | PG           |

## M07 — identity, governance and visible non-AI journeys

Identity trust and synthetic provisioning are different from real proofing. The
existing navigable prototype remains disconnected; browser verification can
advance independently of clinical scope. Authenticated clients use generated
contracts, not prototype fixtures masquerading as backend success.

| ID         | PR title                                                | Acceptance / focused check                                                                                                                      | h   | Component                 | Type           | Needs                 | Gate               |
| ---------- | ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | --- | ------------------------- | -------------- | --------------------- | ------------------ |
| M07-T01.01 | Specify identity-provider trust boundary                | One issuer/subject/tenant-link and OIDC/PKCE/session mapping contract, rotation/revocation test matrix; provider selection remains explicit     | 3   | docs                      | design         | M00-T07.01            | -                  |
| M07-T01.02 | Implement selected synthetic issuer verification        | One trusted verifier adapter rejects wrong issuer/audience/signature/expiry; maps evidence only, does not grant chart access                    | 4   | ehrfire-access            | implementation | M07-T01.01            | ID                 |
| M07-T01.03 | Bind login callback to verified principal links         | One OIDC callback seam validates state/nonce/PKCE/session and approved tenant linkage; forged/body-provided actor tests deny                    | 4   | hipercare-ehrfire         | implementation | M07-T01.02            | ID                 |
| M07-T01.04 | Verify identity lifecycle revocation                    | Disabled account/link/key rotation tests invalidate current synthetic sessions/evidence without cross-tenant relinking                          | 4   | ehrfire-access            | test           | M07-T01.03            | ID                 |
| M07-T02.01 | Verify extension migrations and immutability            | Disposable PostgreSQL retained-label upgrades and grant/fact/decision UPDATE/DELETE guards pass under runtime role                              | 4   | ehrfire-access            | verification   | M01-T03.03            | PG                 |
| M07-T03.01 | Add one approved object/property read policy            | One selected resource's field/security-label policy intersects role/grant/assignment/purpose; role-only, unknown-label and wrong-version deny   | 4   | ehrfire-access            | implementation | M00-T07.01            | CLIN               |
| M07-T03.02 | Verify organization role/assignment intersections       | Selected proofed workforce fixtures test expired membership/role/care assignment and narrowed direct versus organization grants                 | 3   | ehrfire-access            | verification   | M07-T03.01,M07-T01.04 | CLIN+ID            |
| M07-T04.01 | Exercise approved policy across repository reads        | SQL-before-materialization assertions for read/vread/history/search/reference targets; denied payloads never load                               | 4   | ehrfire-access            | test           | M07-T03.01,M04-T04.01 | CLIN+PG            |
| M07-T04.02 | Exercise obligations across grouped operations          | One approved obligation handler plus REST/Bundle/snapshot bypass-negative tests; unsupported obligations continue denying                       | 4   | ehrfire-core              | test           | M07-T04.01,M06-T04.01 | CLIN+PG            |
| M07-T05.01 | Bind self-access to verified patient link               | Same-tenant read/history policy remains independent of practitioner revocation; wrong/unproofed patient links deny                              | 4   | ehrfire-access            | implementation | M07-T01.04,M05-T06.01 | CLIN+ID            |
| M07-T05.02 | Specify represented-custodian self-access limits        | One approved multi-custodian scenario with explicit authority and denial cases; no implicit cross-tenant entitlement or federation              | 3   | docs                      | design         | M07-T05.01            | CLIN               |
| M07-T05.03 | Add one approved patient export request contract        | Bounded selection/receipt DTO and authority/retention tests; no bulk worker or direct download activation                                       | 4   | ehrfire-api               | implementation | M07-T05.01            | CLIN               |
| M07-T05.04 | Decompose selected custodian/export execution           | Turn approved federation and export-delivery design into per-adapter/per-endpoint ≤4h tasks; keep VS-15 open until execution evidence exists    | 2   | docs                      | design         | M07-T05.02,M07-T05.03 | CLIN+SELECT        |
| M07-T06.01 | Add authenticated direct-grant create/accept API        | Reuse existing versioned domain transitions; actor/tenant/terms/idempotency/CSRF tests; no chart action permission implied                      | 4   | ehrfire-access            | implementation | M07-T01.04            | CLIN+ID            |
| M07-T06.02 | Add authenticated organization-grant API                | Bind exact organization/scope and separate acceptance authority; wrong-role/assignment/terms tests reject                                       | 4   | ehrfire-access            | implementation | M07-T06.01,M07-T03.02 | CLIN+ID            |
| M07-T06.03 | Add narrowing and revocation API                        | Expected-version check and terminal revocation reuse domain methods; stale/replay/conflicting-actor tests pass                                  | 4   | ehrfire-access            | implementation | M07-T06.01            | CLIN+ID            |
| M07-T07.01 | Compile one canonical Consent profile into policy facts | Pure versioned compiler for the approved Consent subset; conflicting/unsupported directives fail closed with source/version links               | 4   | ehrfire-access            | implementation | M05-T04.04,M00-T07.01 | CLIN               |
| M07-T07.02 | Commit Consent and enforcement revision together        | Explicit repository hook plus atomic Consent/projection/authority/audit tests; failure leaves neither side advanced                             | 4   | ehrfire-access            | implementation | M07-T07.01,M04-T05.02 | CLIN+PG            |
| M07-T07.03 | Verify Consent conflict and concurrent revocation       | Two-connection update/read race, rejected conflict and rollback tests use approved precedence rules, not synthetic grant equivalence            | 4   | ehrfire-access            | verification   | M07-T07.02            | CLIN+PG            |
| M07-T08.01 | Verify synthetic revocation races on PostgreSQL         | Membership/grant/policy change between decision and commit invalidates reads/retries; no cached permit accepted                                 | 4   | ehrfire-access            | verification   | M07-T02.01,M04-T04.01 | PG                 |
| M07-T08.02 | Verify long-lived client loses authority                | Existing valid session/delegation cannot reuse revoked read/snapshot/review context; no token-validity-only authorization                       | 4   | ehrfire-access            | test           | M07-T01.04,M06-T05.02 | ID+PG              |
| M07-T09.01 | Specify one approved representative authority case      | Evidence issuer/scope/expiry/conflict/majority transition checklist; all unselected guardian/incapacity/post-mortem cases remain denied         | 3   | docs                      | design         | M00-T05.01            | CLIN+SELECT        |
| M07-T09.02 | Implement that representative evaluator                 | Distinct actor and represented patient, expiring evidence and one conflict rule with denial tests; no global guardian shortcut                  | 4   | ehrfire-access            | implementation | M07-T09.01,M07-T05.01 | CLIN+SELECT        |
| M07-T10.01 | Define one approved clinical action policy              | Separate contribution/finalize/amend/archive action and field ceilings for the selected journey; default read grants cannot authorize mutations | 4   | ehrfire-access            | implementation | M07-T03.01            | CLIN               |
| M07-T10.02 | Test signed-content mutation denials                    | One finalization/amendment path rejects patient overwrite, stale versions and direct repository bypass; native status alone grants nothing      | 3   | ehrfire-access            | test           | M05-T07.03            | CLIN               |
| M07-T11.01 | Specify selected break-glass state machine              | Explicit eligibility/reason/scope/expiry/notification/review rules from reviewers; unsupported policy denies, not an emergency toggle           | 3   | docs                      | design         | M00-T05.01            | CLIN+SELECT        |
| M07-T11.02 | Implement narrow emergency-session evaluation           | One approved read scope with expiry and ordinary deny ceilings; unauthorized/expired/wrong-patient tests                                        | 4   | ehrfire-access            | implementation | M07-T11.01,M07-T04.01 | CLIN+SELECT        |
| M07-T11.03 | Add emergency review/notification intent                | Atomic content-free review-required intent with idempotent delivery/reviewer authorization tests; no direct email/PHI                           | 4   | ehrfire-access            | implementation | M07-T11.02,M04-T10.02 | CLIN+SELECT+ID     |
| M07-T12.01 | Design denial-audit persistence outside rollback        | ADR and versioned content-free sink contract define transaction, outage, retention and gap-detection behavior; access always fails closed       | 3   | ehrfire-access            | implementation | -                     | -                  |
| M07-T12.04 | Implement the selected content-free denial sink         | One adapter implements the reviewed contract; rollback, sink failure and duplicate receipt tests preserve denial without a new chart authority  | 4   | ehrfire-access            | implementation | M07-T12.01            | -                  |
| M07-T12.02 | Add authorized transparency query                       | One bounded patient/authority-scoped disclosure mapper with minimal actor/time/action fields and sensitive-event denial tests                   | 4   | ehrfire-access            | implementation | M07-T05.01,M07-T12.04 | CLIN               |
| M07-T12.03 | Verify denial sink and decision chains under failure    | Disposable process/transaction failures cannot erase acknowledged deny evidence or leak raw request data; checker detects gaps                  | 4   | ehrfire-access            | verification   | M07-T12.04,M07-T02.01 | PG                 |
| M07-T13.01 | Verify exact policy-pack selection on declared matrix   | Empty/default/unknown/hash-drift registry tests fail closed; only explicit synthetic pack is test-selectable                                    | 2   | hipercare-access-policies | verification   | M01-T09.03            | ENV                |
| M07-T13.02 | Package one approved private policy overlay             | Exact version/hash and public-hook-only import tests; no invented state law or public dependency on private code                                | 4   | hipercare-access-policies | implementation | M07-T03.01,M05-T04.04 | CLIN               |
| M07-T14.01 | Verify synthetic authorization matrix                   | Run direct/org/self/read/version/label/reference/tenant cases on declared libraries; attach explicit uncovered clinical dimensions              | 3   | ehrfire-access            | verification   | M01-T09.03            | ENV                |
| M07-T14.02 | Verify selected clinical race matrix                    | Reuse PG cases for Consent/representative/emergency only if selected; attach per-case evidence, no overall approval inferred                    | 4   | ehrfire-access            | verification   | M07-T07.03,M07-T04.02 | CLIN+PG            |
| M07-T15.01 | Add browser navigation smoke harness                    | Visit root/help and one deep link/back-forward/unknown-ID path on existing prototype; assert no application API calls or browser persistence    | 4   | hipercare-web             | test           | -                     | BROWSER            |
| M07-T15.02 | Verify synthetic clinician walkthrough in browser       | Patient search → encounter → fixed note final/amend preview → history; reset and simulation labels asserted, no API or clinical signature       | 3   | hipercare-web             | verification   | M07-T15.01            | BROWSER            |
| M07-T15.03 | Add one authorized record-read page adapter             | Generated client plus loading/empty/denied/stale states for a selected patient overview, separate from disconnected prototype state             | 4   | hipercare-web             | implementation | M06-T07.03,M07-T05.01 | CLIN+ID            |
| M07-T15.04 | Add one authorized encounter action adapter             | One approved finalize/amend interaction with explicit confirmation, current revision and error states; tests prevent optimistic chart authority | 4   | hipercare-web             | implementation | M07-T15.03,M05-T07.02 | CLIN+ID            |
| M07-T16.01 | Verify disconnected patient-governance walkthrough      | Browser grant preview/revoke/stale/reset and self-preview distinctions; no input/export/network authority implied                               | 3   | hipercare-web             | verification   | M07-T15.01            | BROWSER            |
| M07-T16.02 | Connect one patient grant-management view               | Generated grant create/accept/revoke client states with CSRF and stale/revoked handling; no runtime identity from fixtures                      | 4   | hipercare-web             | implementation | M07-T06.03,M06-T06.01 | CLIN+ID            |
| M07-T16.03 | Connect one transparency/amendment request view         | One selected request/read workflow with minimal fields and denial states; never overwrite authoritative history                                 | 4   | hipercare-web             | implementation | M07-T12.02,M06-T06.02 | CLIN+ID            |
| M07-T17.01 | Audit keyboard/focus on one core route sequence         | Browser tab/skip-link/dialog/back-navigation checks with reproducible defect list; fixing all defects is not part of this verification          | 3   | hipercare-web             | verification   | M07-T15.01            | BROWSER            |
| M07-T17.02 | Audit responsive and screen-reader semantics            | One narrow and one wide viewport plus one screen-reader journey; record labels/table/live-region defects without declaring full accessibility   | 3   | hipercare-web             | verification   | M07-T15.01            | BROWSER            |
| M07-T17.03 | Add selected authenticated non-AI E2E scenario          | One synthetic clinician/patient journey with revoked/stale denial and immutable history assertions; no real PHI                                 | 4   | hipercare-web             | test           | M07-T15.04,M07-T16.02 | CLIN+ID+PG+BROWSER |
| M07-T18.01 | Assemble non-AI checkpoint review packet                | Map each PLAN §19.1 requirement to actual evidence or gap; named reviewer decisions remain pending until received                               | 3   | docs                      | verification   | M07-T17.03            | CLIN               |
| M07-T19.01 | Scope one later mobile journey                          | Document selected web-contract reuse, secure-storage/notification constraints and per-screen ≤4h backlog; offline PHI stays disabled            | 3   | hipercare-mobile          | design         | M07-T18.01            | SELECT+CLIN        |

## M08 — durable no-model runs and explicit review boundaries

The existing SDK, run/step/draft/review records and blocked proposal intents are
reused. Accepting a synthetic draft is **not** chart promotion. Live promotion
and model execution remain separate, approved work after non-AI acceptance.

| ID         | PR title                                                  | Acceptance / focused check                                                                                                                                                | h   | Component                          | Type           | Needs                            | Gate       |
| ---------- | --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ---------------------------------- | -------------- | -------------------------------- | ---------- |
| M08-T01.01 | Verify AsyncJob runtime and worker boundaries             | Declared-matrix lifecycle/cancel/retry and worker import/message-envelope tests; assert no registered clinical task or model call                                         | 3   | hipercare-core,hipercare-ai-worker | verification   | M01-T13.02                       | ENV        |
| M08-T02.01 | Verify SDK package isolation and version handling         | Independent no-I/O contract/plugin tests reject unsupported definition/safety/input versions; no Django/chart/model dependency                                            | 3   | pipeline-sdk                       | verification   | M01-T09.03                       | ENV        |
| M08-T02.02 | Verify step replay after process interruption             | One disposable run resumes from persisted steps without duplicate draft or a competing job authority; bounded no-model plugin only                                        | 4   | hipercare-core                     | verification   | M08-T01.01,M08-T02.01            | PG         |
| M08-T02.03 | Specify one additional plugin capability                  | Versioned no-I/O capability/input/output contract and denial tests; dynamic loading, external calls and clinical execution remain excluded                                | 3   | pipeline-sdk                       | design         | M08-T02.01                       | SELECT     |
| M08-T03.01 | Implement selected injected HTTP snapshot transport       | Bounded timeout/size and authenticated request binding with fake-server tests; no response Bundle persisted or logged                                                     | 4   | ehrfire-client                     | implementation | M06-T05.02,M06-T07.01            | ID         |
| M08-T03.02 | Bind one no-model step to fresh snapshot references       | Persist version/hash/authority references only; resolve again on retry, reject stale selection and keep default demo disconnected                                         | 4   | hipercare-core                     | implementation | M08-T03.01,M06-T05.03            | CLIN+ID    |
| M08-T04.01 | Reauthorize snapshot access before step and retry         | Injected authority change denies after enqueue/before read; broker envelope still contains only opaque identifiers                                                        | 4   | hipercare-core                     | test           | M08-T03.02,M07-T08.02            | CLIN+ID    |
| M08-T04.02 | Reauthorize review against current input authority        | Review-time revocation/changed input tests reject previously valid run context; workers cannot self-approve                                                               | 4   | hipercare-core                     | test           | M08-T04.01                       | CLIN+ID    |
| M08-T05.01 | Verify durable dispatch and acknowledgment races          | PostgreSQL simultaneous dispatch/claim, lost-ack and stale-lease tests leave one authoritative job/attempt and preserved delivery intent                                  | 4   | hipercare-core                     | verification   | M01-T03.03,M08-T01.01            | PG         |
| M08-T05.02 | Rehearse real broker redelivery and poison handling       | One disposable RabbitMQ profile demonstrates delayed/duplicate delivery, bounded retry and reconciliation after worker crash                                              | 4   | hipercare-ai-worker                | verification   | M08-T05.01,M01-T10.02            | PG         |
| M08-T05.03 | Verify operator reconciliation/adoption safety            | Explicit historical-job adoption/retry tests cannot cross tenants, silently adopt jobs or reset terminal review decisions                                                 | 3   | hipercare-core                     | verification   | M08-T05.01                       | PG         |
| M08-T07.01 | Verify existing synthetic review in a browser             | Authorized session and opt-in backend; accept/edit/reject/stale/denied cases create immutable decisions and blocked intents, not chart writes                             | 4   | hipercare-web                      | verification   | M01-T13.02                       | PG+BROWSER |
| M08-T07.02 | Bind review actor to selected verified clinician identity | Replace no identity assumptions: verified role/link plus owner/tenant policy; negative actor/property tests and generated errors agree                                    | 4   | hipercare-core                     | implementation | M07-T01.04,M08-T04.02            | CLIN+ID    |
| M08-T07.03 | Add one verified review-client flow                       | Generated DTOs, explicit confirmation, stale/revoked states and CSRF tests; keep prototype and authorized route visibly separate                                          | 4   | hipercare-web                      | implementation | M08-T07.02,M06-T07.03            | CLIN+ID    |
| M08-T08.01 | Specify one approved proposal contract                    | Exact input/current versions, clinician action, target fields, replay hash and EHR-owned validation obligations; unknown fields/actions deny                              | 3   | ehrfire-core                       | design         | M07-T18.01                       | CLIN       |
| M08-T08.02 | Persist proposal receipt without chart promotion          | One tenant/actor/request-bound idempotent receipt with changed-body/replay tests; defaults continue creating blocked intent only                                          | 4   | ehrfire-core                       | implementation | M08-T08.01                       | CLIN       |
| M08-T08.03 | Validate one selected proposal before promotion           | Reauthorize actor/action and verify input/current versions plus approved profile/terminology; fake stale/revoked/invalid cases deny                                       | 4   | ehrfire-core                       | implementation | M08-T08.02,M05-T05.03,M07-T10.01 | CLIN+ID    |
| M08-T08.04 | Commit one approved proposal action atomically            | New resource version, receipt, provenance/audit/outbox commit together; duplicate acceptance and injected-failure tests on PostgreSQL                                     | 4   | ehrfire-core                       | implementation | M08-T08.03,M04-T05.03            | CLIN+ID+PG |
| M08-T08.05 | Submit one reviewed proposal through generated API        | Pipeline uses authenticated EHRFire API, not ORM; receipt/replay/conflict tests preserve separate databases and explicit clinician action                                 | 4   | hipercare-core                     | implementation | M08-T08.04,M06-T06.03            | CLIN+ID    |
| M08-T09.01 | Connect one identifier-only invalidation consumer         | Selected resource/authority event adapter validates peer/tenant/version and deduplicates receipt; invalid event cannot revoke unrelated work                              | 4   | hipercare-core                     | implementation | M04-T10.02,M08-T04.01            | ID+CLIN    |
| M08-T09.02 | Link one run/review to EHRFire provenance receipt         | Exact input/output/decision/event references across services; no clinical payload, prompt or hidden reasoning in events/logs                                              | 4   | hipercare-core                     | implementation | M08-T08.05,M08-T09.01            | CLIN+ID    |
| M08-T10.01 | Rehearse disconnected no-model recovery end to end        | API/worker restart and duplicate review preserve one immutable draft/decision; accepted simulation still cannot mutate chart                                              | 4   | hipercare-core                     | verification   | M08-T05.02,M08-T07.01            | PG+BROWSER |
| M08-T10.02 | Rehearse one approved promotion failure sequence          | Snapshot denial, revoke-after-enqueue and lost-response replay across both APIs yield no unauthorized or duplicate promoted version                                       | 4   | hipercare-core                     | verification   | M08-T08.05,M08-T09.02            | CLIN+ID+PG |
| M08-T11.01 | Prepare bounded model intended-use packet                 | One candidate workflow/stage/mapping, non-goals and clinical evaluation questions; no model/provider choice treated as approved                                           | 3   | docs                               | decision       | M00-T04.01                       | -          |
| M08-T11.02 | Prepare provider/privacy and attack-evaluation packet     | Minimum data, retention/terms, prompt/document abuse, monitoring, rollout/kill-switch and review thresholds for the same candidate; approval fields remain unsigned       | 3   | docs                               | decision       | M08-T11.01                       | -          |
| M08-T12.01 | Register one approved worker stage behind allowlist       | No-model adapter test proves approved stage/schema/limits and default-off behavior; no provider call in this PR                                                           | 4   | hipercare-ai-worker                | implementation | M08-T10.02                       | MODEL+CLIN |
| M08-T12.02 | Adapt one approved provider response to draft schema      | Mocked provider timeout/malformed/unsafe-output tests preserve needs_review and explicit provenance; no hidden reasoning retained                                         | 4   | hipercare-ai-worker                | implementation | M08-T12.01                       | MODEL      |
| M08-T12.03 | Run one bounded synthetic model evaluation                | Explicitly authorized calls on fixed synthetic cases, reviewed data/cost limits and recorded validator outcomes; clinical approval remains separate                       | 4   | hipercare-ai-worker                | verification   | M08-T12.05                       | MODEL+NET  |
| M08-T12.04 | Record evaluation and activation decision evidence        | Compare measured cases to approved criteria and unresolved hazards; failed/incomplete evidence keeps execution disabled                                                   | 2   | docs                               | verification   | M08-T12.03                       | MODEL      |
| M08-T12.05 | Verify selected model kill-switch behavior                | With mocked provider transport, disable approved execution between enqueue and step; new calls stop, safe run state and minimal audit remain; rollback rehearsal recorded | 4   | hipercare-ai-worker                | test           | M08-T12.02                       | MODEL      |

## M09 — selected expansion and operational proof

Resource expansion rows introduce only the named bounded repository seam. Before
any exposure, the resource needs its own mapping/profile/search/API/authorization
and acceptance slices, as recorded by the decomposition rows. Unselected
prescribing, inpatient and integration work is not part of the synthetic MVP.

| ID         | PR title                                                | Acceptance / focused check                                                                                                                                                    | h   | Component                | Type           | Needs                            | Gate                |
| ---------- | ------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ------------------------ | -------------- | -------------------------------- | ------------------- |
| M09-T01.01 | Add selected DiagnosticReport repository seam           | One approved status/reference subset through ordinary JSON lifecycle with tenant/replay/audit tests; no result notification or REST activation yet                            | 4   | ehrfire-core             | implementation | M05-T03.01                       | SELECT+CLIN         |
| M09-T01.02 | Add selected ServiceRequest repository seam             | One approved resource/profile registration with lifecycle and reference-denial tests; storage is not ordering authority                                                       | 4   | ehrfire-core             | implementation | M05-T03.01                       | SELECT+CLIN         |
| M09-T01.03 | Add selected Specimen repository seam                   | One selected profile/reference subset and synthetic lifecycle tests; no lab integration                                                                                       | 4   | ehrfire-core             | implementation | M05-T03.01                       | SELECT+CLIN         |
| M09-T01.04 | Add selected ImagingStudy reference seam                | Metadata/reference-only JSON lifecycle and hostile-link tests; no image transport/viewer or remote fetch                                                                      | 4   | ehrfire-core             | implementation | M05-T03.01                       | SELECT+CLIN         |
| M09-T01.05 | Decompose remaining selected diagnostic support         | Per-selected-resource mapping, API/search, result-state provenance and conformance leaf specs; keep matrix dimensions unaccepted until completed                              | 3   | docs                     | design         | M00-T06.01                       | SELECT+CLIN         |
| M09-T02.01 | Add selected Medication repository seam                 | One approved profile/terminology binding with lifecycle and deny tests; no prescribing or medication recommendation                                                           | 4   | ehrfire-core             | implementation | M05-T05.03                       | SELECT+CLIN         |
| M09-T02.02 | Add selected MedicationRequest repository seam          | One selected structure/reference subset and lifecycle tests; ordering/transmission stays disabled                                                                             | 4   | ehrfire-core             | implementation | M09-T02.01                       | SELECT+CLIN         |
| M09-T02.03 | Add selected MedicationStatement repository seam        | Explicit source assertions and approved profile binding with replay/tenant tests; no reconciliation logic inferred                                                            | 4   | ehrfire-core             | implementation | M09-T02.01                       | SELECT+CLIN         |
| M09-T02.04 | Add selected CarePlan repository seam                   | One approved structure/reference subset and ordinary lifecycle tests; no autonomous care action                                                                               | 4   | ehrfire-core             | implementation | M05-T03.01                       | SELECT+CLIN         |
| M09-T02.05 | Decompose remaining selected medication/care support    | Separate mapping, terminology, action authority, search/API and conformance leaf specs per selected type; prescribing remains its own gate                                    | 3   | docs                     | design         | M00-T06.01                       | SELECT+CLIN         |
| M09-T03.01 | Specify one additional search parameter                 | Pick one number/quantity/URI/composite/modifier/include behavior; exact semantics, policy filtering and limits recorded, others remain rejected                               | 3   | ehrfire-fhir-r5          | design         | M04-T07.01                       | SELECT+CLIN         |
| M09-T03.02 | Implement that parameter's extraction only              | One versioned extractor/index migration with boundary/precision/absent-value tests; no HTTP exposure yet                                                                      | 4   | ehrfire-core             | implementation | M09-T03.01                       | SELECT+CLIN         |
| M09-T03.03 | Implement that parameter's authorized query             | SQL predicate and bounded API contract with hidden-target/property/tenant/limit tests; no unrestricted chaining/includes                                                      | 4   | ehrfire-api              | implementation | M09-T03.02,M07-T04.01            | SELECT+CLIN         |
| M09-T03.04 | Verify that search parameter's cost and semantics       | One bounded disposable dataset, query-plan/latency and official positive/negative cases; record remaining index/semantics issues separately                                   | 4   | ehrfire-api              | verification   | M09-T03.03                       | SELECT+CLIN+PG      |
| M09-T04.01 | Specify one selected import/export job                  | One source/target/version mapping, reconciliation/idempotency/quota/authority contract and per-stage ≤4h follow-ups; no bulk handler or external adapter selected implicitly  | 3   | docs                     | design         | M00-T04.01                       | SELECT+CLIN         |
| M09-T04.02 | Add selected EHR-owned job envelope                     | Identifier-only task contract and replay/tenant/authority tests for one approved import/export/index operation; no Pipeline chart ORM                                         | 4   | ehrfire-core             | implementation | M09-T04.01                       | SELECT+CLIN         |
| M09-T05.01 | Verify generic HTTP/session controls on declared matrix | Body/target/rate bounds, no-store and session termination/absolute lifetime tests in each composition; no OIDC/TLS claim                                                      | 3   | ehrfire-security         | verification   | M01-T09.03                       | ENV                 |
| M09-T05.02 | Configure one selected TLS/secret-injection profile     | No secrets in source; static tests reject insecure cookie/TLS settings and unresolved secrets; actual handshake is a separate task                                            | 4   | infra                    | implementation | M01-T13.04                       | OPS                 |
| M09-T05.03 | Verify TLS and identity session cutover                 | Disposable endpoint verifies secure headers/cookies, expired session rejection and reauthentication; no production login or retained session reset                            | 4   | infra                    | verification   | M09-T05.02,M07-T01.04            | OPS+ID+PG           |
| M09-T05.04 | Separate migration/runtime database roles               | One reusable role bootstrap pattern denies DDL/guard alteration to runtime credentials; validate first on EHRFire disposable DB                                               | 4   | infra                    | implementation | M04-T08.01                       | OPS+PG              |
| M09-T05.05 | Apply least-privilege pattern to Pipeline               | Disposable Pipeline runtime role cannot use EHRFire credentials, alter guards or perform DDL; legal job transactions still succeed                                            | 3   | infra                    | verification   | M09-T05.04                       | OPS+PG              |
| M09-T05.08 | Verify object-adapter namespace permissions             | One disposable storage role denies foreign object namespace, unscanned content and direct client access; authorized server reads succeed                                      | 3   | infra                    | verification   | M05-T08.03                       | OPS+PG              |
| M09-T05.06 | Rehearse one credential/key rotation                    | One selected service key, bounded overlap, revocation and rollback test on disposable infrastructure; record unresolved provider-specific steps                               | 4   | infra                    | verification   | M09-T05.03                       | OPS+PG              |
| M09-T05.07 | Verify shared request-limit backend                     | One approved multiprocess counter topology rejects overload across workers, fails safely and logs no PHI; LocMem is not accepted as distributed                               | 4   | ehrfire-security         | verification   | M09-T05.01                       | OPS+PG              |
| M09-T06.01 | Validate selected RabbitMQ topology policy              | One reviewed profile's TLS/vhost/queue/dead-letter/limits configuration with negative credential tests; no public broker/Flower/Beat                                          | 4   | infra                    | verification   | M01-T10.02                       | OPS+PG              |
| M09-T06.02 | Rehearse backpressure and broker restart                | Bound worker concurrency/admission, restart broker and reconcile delivery intents; no result backend authority or lost accepted job                                           | 4   | hipercare-core           | verification   | M09-T06.01,M08-T05.02            | OPS+PG              |
| M09-T07.01 | Measure one policy-filtered search workload             | Fixed synthetic dataset/query plan, denial rate and p95 recording; propose no SLO from an in-process microbenchmark                                                           | 4   | hipercare-operations-kit | verification   | M07-T04.01                       | PG+CLIN             |
| M09-T07.02 | Measure one snapshot/write workload                     | Fixed bounded concurrency and dataset; measure snapshot bounds and JSON/projection growth; no production patient data                                                         | 4   | hipercare-operations-kit | verification   | M06-T05.03,M04-T05.02            | PG+CLIN+ID          |
| M09-T07.03 | Measure delivery and audit pressure                     | One bounded failure/backlog run records lag, throughput and overload behavior using aggregate labels only                                                                     | 4   | hipercare-operations-kit | verification   | M08-T05.02,M07-T12.03            | PG                  |
| M09-T07.04 | Draft measured SLO/alert proposal                       | Map measured workloads to candidate thresholds and operator actions; accountable SLO approval remains explicitly pending                                                      | 2   | docs                     | documentation  | M09-T07.01,M09-T07.02,M09-T07.03 | -                   |
| M09-T08.01 | Specify consistent encrypted recovery set               | Selected two-DB/object/audit/outbox/run checkpoint procedure, keys/holds and RPO/RTO questions; inventory equality is not restore proof                                       | 3   | docs                     | design         | -                                | OPS                 |
| M09-T08.02 | Restore one disposable EHRFire backup                   | Authorized encrypted backup/decrypt/restore with actual DB hash/history/role checks; only newly created synthetic disposable targets                                          | 4   | hipercare-operations-kit | verification   | M09-T08.01                       | OPS+PG              |
| M09-T08.03 | Restore disposable Pipeline and object references       | Restore synthetic product jobs plus approved encrypted object sample; dangling/missing/integrity failures detected, no retained data changes                                  | 4   | hipercare-operations-kit | verification   | M09-T08.01,M05-T08.04            | OPS+PG              |
| M09-T08.04 | Reconcile one restored cross-service checkpoint         | Replayed outbox/delivery/review receipts match restored versions and artifacts; measure achieved recovery time and remaining gaps                                             | 4   | hipercare-operations-kit | verification   | M09-T08.02,M09-T08.03            | OPS+PG              |
| M09-T09.01 | Produce one Python artifact supply-chain report         | Declared lock/license/vulnerability/SBOM evidence for one public package closure; report findings, do not silently change pins                                                | 3   | scripts                  | verification   | M02-T10.02                       | ENV+NET             |
| M09-T09.02 | Produce one frontend dependency report                  | Pinned workspace lock/license/vulnerability/SBOM evidence, no publication or blanket clean bill from scanner success                                                          | 3   | scripts                  | verification   | M01-T13.03                       | ENV+NET             |
| M09-T09.03 | Pin and verify one image digest/build provenance        | Reviewed exact base digest and reproducible artifact evidence for one image; no floating latest or automatic deployment                                                       | 4   | infra                    | verification   | M01-T09.04                       | PG+NET              |
| M09-T09.04 | Inventory remaining supply-chain and security reviews   | Enumerate other package/image closures and independent security/hazard findings as ≤4h follow-ups; keep overall acceptance open                                               | 3   | docs                     | documentation  | M09-T09.01,M09-T09.02,M09-T09.03 | -                   |
| M09-T10.01 | Draft one deployment incident-response runbook          | Content-free incident triage, escalation and audit-review rehearsal with unresolved contacts marked pending; no invented on-call commitments                                  | 3   | docs                     | documentation  | -                                | -                   |
| M09-T10.02 | Draft selected patient-rights/support handoff           | Approved jurisdiction/workflow-specific escalation, accessibility and training checklist; do not invent retention or consent law                                              | 3   | docs                     | documentation  | M07-T18.01                       | CLIN+OPS            |
| M09-T10.03 | Rehearse one operator/user handoff scenario             | Bounded synthetic tabletop with actual observations and action items; human-factors/reviewer acceptance not inferred                                                          | 3   | docs                     | verification   | M09-T10.01,M09-T10.02            | CLIN+OPS            |
| M09-T11.01 | Assemble release verification matrix                    | Link existing per-suite runtime/official/browser/build/restore evidence and exact gaps; split reruns by component, not one giant check-all issue                              | 3   | docs                     | verification   | M01-T13.01,M01-T13.02,M01-T13.03 | -                   |
| M09-T11.02 | Verify one selected end-to-end release candidate        | Execute one approved non-AI scenario against pinned disposable candidate; record versions, failures and applicable deferred AI/publication gates                              | 4   | hipercare-operations-kit | verification   | M07-T18.01,M09-T08.04,M09-T11.01 | CLIN+OPS+PG+BROWSER |
| M09-T12.01 | Prepare rollout/rollback approval packet                | Bind selected capabilities, data/providers, hazards and recovery evidence to decision fields; no approval inferred from preparation                                           | 3   | docs                     | decision       | M09-T11.02                       | CLIN+OPS            |
| M09-T13.01 | Scope one optional external integration                 | Select exactly one n8n/CDS Hooks/SMART/external-EHR/legacy-FHIR/XML/inpatient/prescribing case; license/security/conformance packet and ≤4h child backlog, not implementation | 3   | docs                     | decision       | M00-T04.01                       | SELECT+CLIN         |

## M10 — optional component release, never automatic publication

Local allowlisted preparation remains private. A release approval is scoped to a
component/version/destination/action; it is not permission to export monorepo
history or publish another package. Repeat the small candidate-specific checks
for each explicitly selected component, adding permanent leaf IDs.

| ID         | PR title                                                   | Acceptance / focused check                                                                                                                                              | h   | Component                | Type           | Needs                 | Gate            |
| ---------- | ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --- | ------------------------ | -------------- | --------------------- | --------------- |
| M10-T01.01 | Prepare one candidate ownership/license worksheet          | Exact candidate paths/notices/contributors/access-license/name/destination questions; current private canonical source and publication denial retained                  | 3   | docs                     | decision       | M00-T08.01            | -               |
| M10-T02.01 | Audit one candidate standalone documentation set           | Check existing README/changelog/build/security/support links against source; mark unassigned contacts and unsupported claims rather than inventing commitments          | 3   | ehrfire-docs             | documentation  | -                     | -               |
| M10-T02.02 | Prepare selected candidate release metadata                | Exact version/license/notices/maintainer/support policy only after actual decisions; negative boundary checks preserve private dependencies                             | 3   | docs                     | documentation  | M10-T01.01,M10-T02.01 | RELEASE         |
| M10-T03.01 | Verify allowlisted local source-copy rejection cases       | Extra file/link/private import/notice drift tests prove no recursive tree/history export; report still denies publication                                               | 3   | hipercare-operations-kit | test           | -                     | -               |
| M10-T03.02 | Review one selected source candidate for sensitive content | Bounded explicit file inventory with independent scan/manual findings; no complete secret/PHI guarantee from heuristics                                                 | 4   | hipercare-operations-kit | verification   | M10-T03.01            | RELEASE         |
| M10-T03.03 | Specify and review selected history disposition            | One candidate's approved history scope, commit-message/binary review and sanitization plan; do not export objects before explicit authorization                         | 4   | docs                     | decision       | M10-T03.02            | RELEASE         |
| M10-T04.01 | Verify one selected installed candidate artifact           | Public-only wheel/sdist and combined migration/generation/client tests applicable to that candidate; exact dependencies and limitations recorded                        | 4   | scripts                  | verification   | M01-T08.06            | ENV+NET         |
| M10-T04.02 | Verify one selected candidate image                        | One approved component image built without private inputs; exact digest/license/SBOM/scan evidence, not release authorization                                           | 4   | scripts                  | verification   | M01-T09.05            | PG+NET          |
| M10-T04.03 | Verify one selected candidate frontend artifact            | Public-only standalone browser build and declared dependency/license/scan evidence; no backend image requirement or publication                                         | 3   | scripts                  | verification   | M06-T07.02            | ENV+NET         |
| M10-T05.01 | Verify current upstream ownership/archive state            | Only after release selection, record actual authoritative remote metadata and action authorization; no implicit repository creation/unarchive                           | 2   | docs                     | verification   | M10-T02.02            | RELEASE+NET     |
| M10-T05.02 | Execute one approved repository preparation action         | Explicit destination/action approval and reviewed export inventory; create or unarchive only that candidate, record result and access settings                          | 2   | docs                     | implementation | M10-T05.01,M10-T03.03 | RELEASE+NET     |
| M10-T06.01 | Rehearse one signed release locally                        | One candidate version, notices, applicable M10-T04 artifact evidence and local signature/failure checks; no upload/tag or requirement to build unrelated artifact kinds | 3   | scripts                  | verification   | M10-T02.02            | RELEASE         |
| M10-T06.02 | Publish one explicitly approved candidate release          | After evidence review and action approval, publish only reviewed signed artifacts/tag to exact destination; record receipts and no private-source leakage               | 3   | docs                     | implementation | M10-T06.01,M10-T05.02 | RELEASE+NET     |
| M10-T07.01 | Prepare canonical-source cutover choice                    | One candidate parity/upgrade/rollback/contribution worksheet; private monorepo remains authoritative until actual signed-off change                                     | 3   | docs                     | decision       | M10-T01.01            | -               |
| M10-T07.02 | Test one pinned external artifact in private consumer      | Approved candidate/version only, parity/upgrade/rollback tests; no uncontrolled sync or second chart; retain local source until cutover approved                        | 4   | scripts                  | verification   | M10-T06.02,M10-T07.01 | RELEASE+ENV+NET |
| M10-T07.03 | Record one approved canonical ownership cutover            | Apply reviewed source-of-truth/contribution/release responsibility change after parity evidence; no bulk deletion/history rewrite                                       | 2   | docs                     | documentation  | M10-T07.02            | RELEASE         |

## Coverage of resource and vertical-slice requirements

PLAN §9 resource checkboxes are dimensions of the parent tasks, not extra
four-hour promises. Patient/Encounter/Observation map to M03/M04/M05-T01;
RelatedPerson/Practitioner/PractitionerRole/Organization/Location to M05-T02;
Appointment/EpisodeOfCare/Condition/AllergyIntolerance/Procedure/DocumentReference
to M05-T03 (attachments additionally M05-T08); selected diagnostics and
medication/care types to M09-T01/T02. Canonical Consent maps to M07-T07,
Provenance/AuditEvent to M04-T08/M07-T12, CapabilityStatement to M06-T01,
OperationOutcome to M06-T02 and Bundle to M06-T04/T05/T08. The support matrix
must retain unaccepted dimensions until their own evidence exists.

PLAN §19.1's non-AI checkpoint is assembled by M07-T18.01; its resource,
authorization, stewardship, UI and standalone acceptance remain conjunctive.
The original §19.2 requirements remain traceable below. These are acceptance
checkpoints, **not** additional issue-sized tasks or new completion claims.

| Checkpoint | Roadmap parent coverage                                                           |
| ---------- | --------------------------------------------------------------------------------- |
| VS-01      | M02-T10, M03-T06, M05-T01, M05-T02                                                |
| VS-02      | M03-T03, M03-T07, M03-T08, M05-T04, M05-T05                                       |
| VS-03      | M04-T01–T07, M05-T01–T03, M06-T01–T03                                             |
| VS-04      | M04-T02, M06-T02                                                                  |
| VS-05      | M07-T03, M07-T04, M07-T14                                                         |
| VS-06      | M06-T05, M08-T03, M08-T04                                                         |
| VS-07      | M08-T11, M08-T12; MODEL approval remains separate                                 |
| VS-08      | M08-T06 historical synthetic delivery; M08-T12 for actual approved model output   |
| VS-09      | M08-T07                                                                           |
| VS-10      | M08-T08                                                                           |
| VS-11      | M04-T08, M08-T09                                                                  |
| VS-12      | M04-T10, M04-T11, M08-T05, M08-T10                                                |
| VS-13      | M01-T03, M01-T08, M02-T10, M10-T04; no publication prerequisite                   |
| VS-14      | Retained scope constraint: publication is optional, not a software task           |
| VS-15      | M07-T05, M07-T12, M07-T16; selected custodian/export child backlog still required |
| VS-16      | M07-T06, M07-T08, M07-T16                                                         |
| VS-17      | M07-T01, M07-T03, M07-T14                                                         |
| VS-18      | M07-T08, M08-T04, M08-T10                                                         |
| VS-19      | M05-T07, M07-T10, M07-T17                                                         |
| VS-20      | M04-T03, M04-T08                                                                  |
| VS-21      | M07-T11, M07-T14, only if approved and selected                                   |
| VS-22      | M01-T05 historical contracts, M01-T06, M07-T04, M07-T14                           |
| VS-23      | M04-T05, M07-T07, M07-T14                                                         |

## Label tooling and local validation

The reviewed label catalog is [scripts/github-labels.json](scripts/github-labels.json).
[scripts/create-github-labels.py](scripts/create-github-labels.py) uses the GitHub
CLI's `label create --force` to create missing labels or update the color and
description of **exact matching names**. Existing issue assignments and unrelated
labels are preserved; no deletion, issue creation, publication or repository
configuration changes are performed. Matching managed labels' metadata will be
overwritten with the reviewed manifest values on apply.

The tool requires an explicit `OWNER/REPO` and targets **github.com** even if the
current directory, Git remote, `GH_REPO` or `GH_HOST` says something else. It does
not infer a private repository destination. Preview needs only Python: it validates
the entire manifest and makes **no subprocess or network calls**. Apply additionally
needs an already authenticated `gh` identity with label-management rights on that
repository; the script never starts interactive login or prints credentials.

```bash
conda activate hipercare
# Offline preview; replace OWNER/REPO with the reviewed destination.
python scripts/create-github-labels.py --repo OWNER/REPO
python scripts/create-github-labels.py --repo OWNER/REPO --dry-run

# Separate explicit operator action; not run while writing this roadmap.
python scripts/create-github-labels.py --repo OWNER/REPO --apply

# Offline tests and focused formatting; do not use legacy check wrappers.
python -m unittest discover -s scripts/tests -p 'test_github_labels.py'
python -m unittest discover -s scripts/tests -p 'test_roadmap.py'
pnpm exec prettier --check ROADMAP.md AGENTS.md scripts/github-labels.json
git diff --check
```

Exit codes: `0` preview/apply completed, `2` invalid arguments/manifest or missing
CLI, `1` remote command failure/timeout. Apply stops at the first failed label.
Changes are not transactional: previously applied labels stay changed, and a
timed-out label may also have applied. Inspect the result, correct authentication,
permissions or connectivity as needed, then rerun; exact-name upserts are safe to
repeat. There is no automatic rollback and no attempt to delete labels.

The roadmap tests check parent coverage, unique leaf IDs, 1–4-hour estimates,
component/type labels, dependency existence/cycles and gate spelling. They cannot
prove that estimates fit a particular developer or that a clinical/operational
decision has been approved. Revalidate sizing and prerequisites before creating
each issue. External GitHub mutation and runtime/clinical acceptance remain
separate from these offline checks.
