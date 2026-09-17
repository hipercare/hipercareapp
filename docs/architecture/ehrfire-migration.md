# EHRFire M00 ownership and migration specification

Status: M00 design with **M01 source migration executed**; retained-data cutover
and exact-matrix/container acceptance are not executed.
Date: 2026-09-14. Milestone task: M00-T03; execution belongs to M01.

## Target source layout

```text
projects/ehrfire/                    # intended-public reusable backend project
  packages/ehrfire-core/             # models, repository, core authorization contracts
  packages/fhir-r5/                  # R5 registry, validation and mapping policy
  apps/api/                         # packaged REST adapters and minimal Django project
extensions/ehrfire_access/           # intended-public in-process policy backend
extensions/hipercare_access_policies/ # private jurisdiction/product policy extensions
services/ehrfire/                    # private thin EHRFire Django composition
services/pipeline/                   # private product/Pipeline Django composition
  api/                              # independently packaged product/run/job modules
  worker/                           # independently packaged, restricted non-HTTP AI
packages/pydantic-djmodel/           # generic MIT generator; Python pydantic_djmodel
packages/api-client/                 # existing private generated product client
packages/contracts/                  # existing contracts; publication undecided
apps/web/                           # separate private React deployment
apps/mobile/                        # separate private Expo client
apps/ehrfire-web/                    # retained standalone UI candidate; undecided
publication/components.toml          # validated source/extraction manifest; publication disabled
```

The proposed underscored filesystem path `packages/pydantic_djmodel` is not
required for isolation. Retain the existing hyphenated directory and distribution
name while keeping `pydantic_djmodel` as the Python namespace. Avoid gratuitous
generic-package path churn. `infra` and `services/n8n` remain the current source
paths until any cosmetic `infrastructure`/`integrations` move is separately
implemented; source isolation does not depend on those names.

## Source and responsibility map

| Source before M01                                                                             | Current target / responsibility                                                                                                           | Classification                                           |
| --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| `projects/emrfire/packages/emrfire-core`                                                      | `projects/ehrfire/packages/ehrfire-core`: clinical tenant/identity, chart repository, versions, indexes, audit/outbox; no private imports | intended-public; preserve Apache-2.0 notices             |
| `projects/emrfire/packages/fhir-r5`                                                           | `projects/ehrfire/packages/fhir-r5`: R5 definitions boundary and generator integration                                                    | intended-public; preserve all dependency notices         |
| `projects/emrfire/apps/api`                                                                   | `projects/ehrfire/apps/api`: reusable REST adapters and minimal standalone project                                                        | intended-public; backend only                            |
| `projects/emrfire/apps/web`                                                                   | `apps/ehrfire-web`: retain shell/assets/tests outside the backend distribution; no automatic merge with HiPerCare UX                      | undecided publication; preserve Apache-2.0 notices       |
| `services/core-api` identity/organizations/capabilities/jurisdictions                         | Pipeline API/product modules; opaque EHR tenant/principal mappings, not a second chart or EHR policy authority                            | private                                                  |
| `services/core-api` jobs/AI-assistance/audit                                                  | Pipeline API modules owning AsyncJob, draft/review state and product audit                                                                | private                                                  |
| `services/core-api` clinical/patient/encounter placeholders and synthetic repository adapters | Inventory dependencies before retirement; do not port a competing chart or activate OpenEMR/R4 compatibility                              | private transitional source                              |
| `services/ai-worker`                                                                          | `services/pipeline/worker`: independent package/image/queue, no inbound HTTP or chart credentials                                         | private                                                  |
| New `services/ehrfire` and private policy extension                                           | Thin Django settings/routing/deployment plus approved private EHR policy hooks; compose installed public packages                         | private                                                  |
| New `extensions/ehrfire_access`                                                               | Core-contract implementation; same EHR process/database/transaction, separate distribution                                                | intended-public; exact release license decision open     |
| Generator                                                                                     | Existing `packages/pydantic-djmodel`, no EHR/jurisdiction/private imports                                                                 | intended-public; preserve MIT provenance                 |
| Web/mobile/design tokens/synthetic fixtures                                                   | Existing client/shared packages; independently tested, no authorization authority                                                         | private until separately classified                      |
| New general EHR client and authorization/event contracts                                      | Versioned declared interfaces; public components cannot depend on private/undecided packages                                              | publication decision needed before any public dependency |
| Deployment configuration, secrets wiring, n8n workflows                                       | Private infrastructure/integration packages; never required by standalone EHRFire                                                         | private                                                  |

Core authorization contracts must live inside an intended-public core package,
not the proposal's private `authorization_contracts` package. Generic event
contracts required by EHRFire likewise belong in its independently declared
public-ready distribution. Private client wrappers may depend on those public
contracts, never the reverse.

## Runtime ownership and composition

The private EHRFire service installs core, REST and approved access/policy
packages and uses the EHRFire database. The private Pipeline service owns a
different database and installs product/run/job packages, not EHR clinical ORM
apps. Both are Django REST backends; a separate frontend reaches them through
the existing same-origin edge. A custom BFF is not required initially.

The minimal public EHRFire project must build, migrate and expose health/metadata
without private packages. Until an approved authorization backend and policies
are configured, it serves no clinical data. A reference project that can boot
is not a third mandatory production service or an enabled clinical deployment.

Clinical identity is not transferred merely by moving product memberships.
Tenant/principal mappings require explicit binding, lifecycle and denial tests.
Private in-process extensions use documented repository/transaction interfaces;
Pipeline uses authenticated API/client contracts. Neither can directly mutate
the chart, broaden a patient grant or become an authorization authority.

## Ordered, non-destructive implementation plan

1. Inventory tracked **and untracked** source, current imports/dependencies,
   migration files, deployment routes and local data locations without reading
   clinical content or secret environment files. Capture baseline checks.
2. Establish public core contracts, private extension points and backend-absence
   denial. Add clean standalone and private-composition tests before moving
   clinical handlers. Maintain deny-by-default flags throughout the transition.
3. Move source as cohesive packages, preserving license/notice/history metadata.
   Update imports, workspace members, package metadata, CI/build contexts,
   CODEOWNERS, boundary/extraction checks and generated manifests together.
4. Move the upstream UI shell outside the Django backend; preserve its license,
   assets and tests. Test frontend-to-API routing without coupling Django to
   React source or frontend build tools.
5. Produce a reviewed mapping of Python modules, Django app labels, model/table
   names, migration dependencies, constraints/indexes, content types/permissions,
   environment variables, headers, API prefixes, image/service/database names and
   job/event identifiers. Do not assume a text substitution is a schema migration.
6. Keep applied migration identities stable initially where possible. If a label
   or table must change, supply explicit state/database migrations and test both
   fresh-install and forward-upgrade paths with synthetic retained histories,
   audit, idempotency records and outbox/job rows. Content-type/permission mapping
   and rollback/recovery must be tested too. Do not rewrite applied history.
7. Provision isolated database users and workload identities. Port product state
   to Pipeline through reviewed migrations; keep the chart in EHRFire. Verify
   wrong-service credentials and unauthorized tenant mappings fail. No volume
   deletion, database reset or automatic startup migration is permitted.
8. Preserve versioned public URLs/headers/contracts until an explicit cutover is
   tested. The current `/fhir/R5` and `X-EMRFIRE-Tenant-ID` are existing interfaces,
   not mandatory new identifiers. No backward compatibility is promised for the
   unreleased prototype, but retained records and queued jobs still need an
   explicit migration/cutover plan.
9. Run independent package builds, combined core/extension migrations, API-client
   parity, negative authorization, PostgreSQL concurrency, broker delivery and
   restart/recovery tests. Keep target paths marked unimplemented until these
   source moves and tests actually occur.
10. Stage operator-reviewed cutover with backup/restore evidence, safe job drain/
    replay, no simultaneous authoritative charts, explicit rollback/roll-forward
    instructions and retained audit. Public repository extraction is a separate
    later release process; no push/mirror/publication is authorized here.

## Implemented namespace and database cutover contract

| Surface                | M01 result                                                                                                                                    |
| ---------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Imports/distributions  | `ehrfire_core`, `ehrfire_fhir_r5`, `ehrfire_api`; distribution names `ehrfire-*`                                                              |
| Django identity        | Keep `emrfire_tenancy` / `emrfire_fhir_store` labels, table names, constraint/index names, migration keys and related names                   |
| Existing hashes/events | Retain deletion hash input and existing stored/outbox identifiers; no silent history rehashing                                                |
| Migration source       | Import relocated validator functions; no renamed migration nodes; additive `0002_optional_json_fields` changes validation options only        |
| Pipeline               | Relocate source but retain `hipercare` / `hipercare_core`, migrations, `/api/v1` schema and legacy health payload service identity `core-api` |
| FHIR interface         | Retain `/fhir/R5`; cut unreleased tenant header to `X-EHRFIRE-Tenant-ID`, no legacy alias; update clients together                            |
| Settings               | `EHRFIRE_*` for EHRFire; distinct database URLs/session secrets/cookie names per composition                                                  |
| Compose                | `ehrfire-api`, `pipeline-api`, `pipeline-worker`; existing `postgres_data` retained, new independent `ehrfire_postgres_data`                  |
| Public UI              | `apps/ehrfire-web`, self-contained TS config and preserved LICENSE/NOTICE; not included in backend wheels/images                              |

Fresh-volume initialization creates separate non-superuser application roles and
new application databases. **It does not transfer existing product or chart data.**
Do not point a new deployment at an empty database and call that a successful
migration. For retained deployments: stop writers, back up and validate restore,
map the exact old database/role ownership, provision new isolated credentials,
restore/transfer only the owning service's data with an explicit operator-reviewed
plan, inspect `showmigrations --plan`, apply forward migrations and verify histories,
content types, audit, outbox and jobs. Keep the prior backup/volumes; never reset
or auto-delete them to get initialization scripts to run. There is no automatic
rollback/drain/replay or retained-data mover in M01.

## Evidence still missing

See `docs/validation/m01-foundation.md`. Source/packages/publication manifest and
Compose isolation checks exist. Diagnostic SQLite API/upgrade tests passed on
local alternate library versions, not the approved pinned matrix. Lock resolution,
independent wheel installs, real database/broker/Caddy/restore acceptance and
retained-data cutover remain unverified. Clinical policy and publication approvals
remain deferred; no identity, snapshot/promotion API or conformance claim is enabled.
