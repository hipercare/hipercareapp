# HiPerCare architecture blueprint

Status: accepted foundation architecture and first connected-pilot direction;
Phase 1 foundation implemented and synthetic-only Connected validation started
18 August 2026

## Executive decision

Build HiPerCare as one adaptive clinical and AI product with two deployment
modes rather than as one replacement EHR for every care setting:

- **HiPerCare Native:** HiPerCare owns the clinical record required by a solo
  physician or clinic that does not already have an EHR.
- **HiPerCare Connected:** an existing clinic or hospital EHR remains the
  clinical system of record while HiPerCare supplies the focused encounter
  workspace, AI pipeline, review lifecycle, and integrations.

**Product and naming boundary:** HiPerCare is the proprietary, non-open-source
application and service described by this plan. HiperHealth is a separate
open-source Python library used by HiPerCare's AI execution service. It is a key
dependency, but it is not the name of the application, hosted service, clinical
record, or user-facing product.

Hospital-connected delivery comes before attempting a complete native hospital
information system. A hospital can use HiPerCare without HiPerCare first
reimplementing ADT, inpatient medication administration, pharmacy, laboratory,
PACS, bed management, billing, and downtime workflows. Native hospital
capabilities may be added incrementally behind the same clinical contracts when
there is a validated need.

The recommended architecture is:

- **Web:** React + TypeScript + Vite, React Router, and TanStack Query.
- **Mobile:** React Native + TypeScript using Expo.
- **Private product core:** Django + Django REST Framework as a modular
  monolith. In Native mode it is also the clinical repository; in Connected
  mode it is the authorization, encounter-experience, AI-governance, and
  integration layer in front of the external EHR.
- **Clinical repository boundary:** versioned domain and FHIR R4 contracts with
  one authoritative implementation per deployment: native Django storage, a
  generic FHIR/SMART integration, or an explicitly supported EHR adapter.
- **Clinical AI execution:** a private Python service, normally FastAPI, that
  wraps a pinned release of the
  [HiperHealth library](https://github.com/hiperhealth/hiperhealth), approved
  skills, model adapters, retrieval, deterministic validation, and evaluation.
- **Application execution:** Celery workers over private RabbitMQ for internal
  AI, document, notification, and maintenance work, with PostgreSQL as
  authoritative job state.
- **Workflow automation:** self-hosted n8n for external EHR/partner
  integrations and operational coordination. n8n never requests HiperHealth
  stages or owns the chart, authorization, or final clinical decision.
- **Data:** PostgreSQL for authoritative HiPerCare state, encrypted object
  storage for documents and derived AI artifacts, and the queue/cache service
  required by the selected deployment. Third-party clinical and operational
  systems keep their own authoritative databases.
- **Identity:** standards-based OpenID Connect. Connected EHR launch uses SMART
  App Launch where available.
- **Interoperability:** FHIR R4 at supported external boundaries, with SMART,
  HL7 v2, DICOMweb, or vendor APIs added only for a selected integration.
- **Runtime:** isolated containers selected through Sugar profiles; immutable
  images and external secret management in staging and production.

Django remains necessary even when an external EHR is selected. It owns the
private product behavior that neither n8n nor a generic EHR should own:
HiPerCare authorization, tenant and deployment context, capability resolution,
immutable AI input snapshots, job/outbox state, reviewable drafts, model
governance, provenance, idempotency, and stable client APIs.

## Architecture

```mermaid
flowchart TD
    U["Clinician or patient"] --> E["TLS edge, WAF and rate limits"]
    E --> C["React web or React Native mobile"]
    C --> A["HiPerCare Django API"]
    A --> P["Capability and authorization policy"]
    A --> R["Clinical repository boundary"]
    R --> ND["Native Django clinical repository"]
    R --> FE["External EHR via FHIR/SMART, HL7, or adapter"]
    A --> D["HiPerCare PostgreSQL and object storage"]
    A --> Q["Transactional outbox and jobs"]
    Q --> N["Private n8n workers"]
    N --> H["Private HiPerCare AI service using HiperHealth"]
    N --> X["Approved external services"]
    H --> A
    N --> A
    FE --> O["Optional ERP, LIS, PACS, or hospital systems"]
```

The browser and mobile app never call n8n, a model provider, PostgreSQL,
object storage, or a third-party EHR with a general-purpose service credential.
All normal access passes through the Django API. A SMART-launched application
may use narrowly scoped, user-delegated EHR access through the approved
integration path, but HiPerCare still records its own security and AI events.

n8n receives opaque job IDs and, when unavoidable, short-lived object
references. It must not receive complete charts or raw documents merely for
convenience. The HiPerCare AI service uses the HiperHealth library and retrieves
the minimum authorized snapshot from Django using a short-lived service grant.

### Source-of-truth rule

Each deployment has exactly one authoritative clinical repository. Native and
external repositories must never become competing copies of the chart.

| Concern | Native mode | Connected mode |
| --- | --- | --- |
| Patient, encounter, observations, signed notes | Django/PostgreSQL | Selected external EHR |
| HiPerCare identity mapping and deployment context | Django/PostgreSQL | Django/PostgreSQL |
| AI input snapshots, jobs, drafts, validation, review provenance | Django/PostgreSQL and encrypted object storage | Django/PostgreSQL and encrypted object storage |
| Accepted clinical result | Written transactionally to native chart | Written through the approved EHR adapter with provenance |
| Billing, inventory, laboratory, imaging | Native modules only when implemented; otherwise an integrated service | Existing authoritative service, optionally including Odoo, LIS, or PACS |
| n8n execution history | Never authoritative | Never authoritative |
| HiperHealth Parquet session | Derived, encrypted execution artifact | Derived, encrypted execution artifact |

### Responsibility boundaries

| Component | Owns | Must not own |
| --- | --- | --- |
| React web/mobile | Contextual presentation, local form state, accessibility, safe local caching | Authorization decisions, clinical truth, long-lived secrets |
| Django API | Identity mapping, RBAC/ABAC, capability profiles, repository selection, native clinical state when selected, consent, audit, transactions, AI drafts, jobs, stable client contracts | Long-running workflow execution or autonomous treatment actions |
| Clinical repository adapter | Mapping, concurrency/version checks, idempotent reads/writes, terminology and provenance translation | UI policy, model execution, a shadow copy of the external chart |
| HiPerCare AI service | Execution of the pinned HiperHealth library, pipelines and skills, model routing, extraction, de-identification, structured output, deterministic checks, evaluation metadata | User sessions, authoritative Parquet charts, direct EHR mutation, final diagnosis/order/prescription |
| Celery/RabbitMQ | Private application execution and identifier-only delivery | Authorization authority, authoritative result state, clinical payloads in messages, direct clinician approval |
| n8n | External connectors, scheduled imports/exports, partner coordination, bounded integration retries, reconciliation | Internal AI/document execution, public product API, authorization authority, source of truth, unreviewed clinical write-back |
| PostgreSQL | Authoritative HiPerCare transactional state and durable job/outbox state | Large raw imaging/document binaries |
| Object storage | Encrypted documents, exports, derived sessions, model artifacts | Publicly accessible patient objects or undocumented retention |
| External EHR/ERP/LIS/PACS | Its explicitly assigned domain of record | HiPerCare AI governance or hidden duplicate workflow state |

Start with a modular monolith rather than distributing the product core across
microservices. Suggested Django apps are `identity`, `organizations`,
`capabilities`, `patients`, `encounters`, `consent`, `clinical`,
`clinical_repositories`, `ai_assistance`, `integrations`, and `audit`. Extract a
component only after it demonstrates independent scaling, isolation, or release
needs. HiperHealth is the justified early exception because its Python/native
dependencies, model access, release cadence, and execution risk differ from the
core API.

## Adaptive product and deployment profiles

Physician, clinic, and hospital experiences share one domain model and codebase.
They are not forks or separate editions. A deployment profile supplies safe
defaults, and an explicit capability registry determines which server actions
and UI workspaces are available.

| Profile | Default capabilities and experience |
| --- | --- |
| Solo practice | Patient search, appointments, outpatient encounter, documents, prescriptions where legally supported, and AI workspace; organization hierarchy stays implicit |
| Clinic | Multiple practitioners, care teams, departments, shared scheduling, referrals, external laboratory flows, billing integration, and stronger role separation |
| Hospital connected | SMART/SSO launch, ADT/context synchronization, orders/results views, departmental queues, PACS links, and write-back to the hospital EHR |
| Hospital native, future | Inpatient admission, locations/beds, nursing, orders, medication administration, pharmacy, laboratory, imaging, and operational resilience only as separately validated modules |

Representative capabilities include:

```text
patients.read            encounters.outpatient       encounters.inpatient
scheduling               clinical-documents          orders
results                   laboratory                  imaging
nursing                   pharmacy                    billing
ai.documentation          ai.extraction               ai.diagnostics
external-ehr              break-glass                 patient-portal
```

The server computes capabilities from the deployment mode, installed/approved
modules, organization configuration, user role, care relationship, purpose of
use, and resource state. The frontend may hide unavailable complexity, but
every operation remains deny-by-default on the server.

The organizational model must scale without forcing hospital concepts into a
solo-practice screen:

```text
Organization
  -> Facility
    -> Department or service
      -> Location, ward, room, or bed
        -> Care team and practitioner assignments
```

Solo deployments can create implicit defaults for this hierarchy. Stable public
identifiers, effective dates, and merge/correction workflows are required so a
deployment can grow without re-keying clinical history.

## Clinical repository boundary

The first implementation supports **Native Django** plus a synthetic FHIR
adapter used by contract tests. Do not build several vendor adapters before a
deployment selects them.

The boundary exposes only the clinical operations HiPerCare actually needs,
not a pretend universal abstraction over every EHR:

- resolve patient, practitioner, organization, location, and encounter context;
- read the minimum authorized longitudinal snapshot for an approved use case;
- create or amend a clinician-signed document with version/provenance checks;
- read and, where authorized, write selected observations, conditions, orders,
  results, medication requests, consents, and document references;
- record external identifiers, version IDs, idempotency keys, and reconciliation
  status without copying the entire chart;
- surface conflicts and partial support rather than silently degrading.

Candidate external backends are evaluated as independent services:

| Candidate | Potential fit | Constraint |
| --- | --- | --- |
| Existing commercial or institutional EHR | Preferred hospital-connected target | Vendor-specific scopes, certification, contracts, sandboxes, and APIs |
| OpenEMR | Optional physician or ambulatory clinic service | Validate exact FHIR/SMART surface and deployment obligations |
| OpenMRS/Bahmni | Optional clinic or hospital service | Multi-service operations and incomplete/implementation-specific FHIR behavior require an adapter |
| GNU Health/Tryton | Optional Python hospital service | Current documented FHIR interface is read-only; avoid private in-process modifications unless separately approved |
| Odoo | Optional ERP for billing, inventory, purchasing, and accounting | Treat as operational, not clinical truth; private in-process clinical modules require a separate licensing and safety decision |
| Medplum or HAPI FHIR | Optional FHIR platform/validator | They are platforms, not complete EHR workflows; avoid creating two authoritative clinical stores |

Selection requires a synthetic vertical slice and an ADR. Configuration is
preferred over forks. If an upstream service must be modified or extended
in-process, reassess licensing, upgrade ownership, security, and clinical
validation before proceeding.

## Authentication and safe client-to-backend connections

### Web

- Serve the web app and `/api` under the same site through the edge proxy.
- Use server-managed sessions in `HttpOnly; Secure; SameSite` cookies. Do not put
  access tokens, refresh tokens, session IDs, or PHI in `localStorage` or
  `sessionStorage`.
- Keep Django CSRF protection enabled for state-changing requests. Use strict
  CORS rules rather than `*`.
- Add a restrictive Content Security Policy, HSTS, clickjacking protection,
  dependency integrity where applicable, and output encoding.
- For SMART launch, exchange and retain tokens only in the server-side
  integration session when possible; never expose a broad backend credential to
  browser code.

### Mobile

- Use OpenID Connect Authorization Code with PKCE in the system browser, not an
  embedded web view.
- Store refresh credentials only in the iOS Keychain or Android Keystore through
  an audited secure-storage module. Never use AsyncStorage for credentials or
  unencrypted PHI.
- Keep offline PHI disabled by default. When a validated use case requires it,
  minimize it, encrypt it with OS-backed keys, apply a short TTL, and clear it
  on sign-out or remote revocation.

### Authorization

Authentication answers who the caller is; every endpoint must also decide
whether that caller may perform that action on that organization, facility,
patient, encounter, field, workflow state, and purpose.

Use deny-by-default authorization combining:

- role: physician, nurse, reviewer, administrator, patient, integration;
- organization, facility, department, and deployment membership;
- care-team or patient relationship;
- purpose of use and selected clinical repository;
- resource and field sensitivity;
- emergency break-glass access with justification, alerts, and review.

Test object-, property-, action-, and repository-level authorization. UUIDs,
hidden menus, external EHR permissions, and SMART scopes do not replace
HiPerCare authorization checks.

### Service-to-service

- Private DNS/networking; expose only the edge proxy publicly.
- Workload identity or short-lived OAuth client credentials between services.
  Use mTLS where the platform supports it.
- HMAC-sign any unavoidable n8n webhook, include timestamp and nonce, reject
  replay, and require an idempotency key.
- Give every EHR adapter a separately scoped identity. Never reuse a human or
  global administrator credential.
- Egress allowlists for HiperHealth and n8n. Enable n8n SSRF protection and
  exclude arbitrary command/filesystem nodes unless an isolated, reviewed
  workflow genuinely needs them.
- Encrypt in transit and at rest using centrally managed keys. Rotate keys and
  credentials; never bake secrets into images or committed environment files.

## HiperHealth and clinical AI safety

HiPerCare uses HiperHealth as a versioned execution library, not as an EHR or an
authorization boundary. Its screening, intake, diagnosis, exam, treatment, and
prescription stages are workflow stages; their outputs remain assistive drafts
until an authorized professional reviews and signs an allowed action.

### Execution boundary

- Install a pinned HiperHealth release in the private `ai-service` image; do not
  install it dynamically in an ordinary n8n Code node.
- n8n requests a stage using an opaque job ID, stage key, approved pipeline
  version, idempotency key, and internal callback route.
- The HiPerCare AI service exchanges the job ID for a short-lived, minimum-data
  snapshot from Django and executes the pinned HiperHealth library.
- Pin every skill, prompt, schema, model adapter, terminology version, and
  deterministic validator. Record exact versions with the result.
- Disable arbitrary runtime skill-channel installation. Git-backed skills must
  be allowlisted, reviewed, pinned to an immutable commit/package digest,
  tested, signed, and promoted through CI.
- Treat HiperHealth Parquet sessions as derived execution artifacts. Encrypt
  them, store them outside n8n, hash/reference them from the job record, apply a
  retention schedule, and never use them as the authoritative chart.
- OCR and native extraction dependencies run in the HiperHealth container with
  resource limits, malware/content checks, and no unnecessary network access.

### Safe result lifecycle

1. The Django API authorizes the request and resolves the authoritative
   repository, encounter, intended use, and permitted HiperHealth stage.
2. It creates an immutable, versioned input snapshot or a reproducible minimum
   data manifest and commits authoritative `AsyncJob` state.
3. The post-commit dispatcher sends only job, tenant, and correlation IDs to a
   private Celery queue; the worker revalidates the persisted job and policy.
4. The Celery worker invokes the HiPerCare AI service, which retrieves the minimum necessary input through a
   short-lived service grant and executes the pinned HiperHealth pipeline.
   Documents and retrieval content are treated as untrusted data, never
   instructions.
5. The model returns a versioned structured schema. It cannot directly invoke a
   clinical repository write.
6. Deterministic validators check required fields, terminology,
   contraindications, ranges, units, evidence references, and policy rules.
7. Django stores the output as an `AIRecommendation` draft, never directly as a
   diagnosis, prescription, order, or signed clinical note.
8. The UI shows evidence, limitations, missing data, and uncertainty. A
   clinician accepts, edits, or rejects the draft.
9. Only a signed clinician action may update the authoritative repository or
   trigger a clinical action. External writes include idempotency, version, and
   provenance checks and may enter reconciliation rather than being assumed
   successful.
10. HiPerCare records the decision, edits, model metadata, evidence references,
    external version, and outcome for audit and evaluation.

Never store or expose hidden model reasoning. Store useful provenance instead:

- use case, HiperHealth pipeline/stage, skill, and prompt-template versions;
- provider, model, and exact model version;
- input snapshot/manifest hash and approved retrieval document IDs;
- structured output and evidence references;
- validator versions and results;
- latency, token/cost metrics, and sanitized error category;
- clinician acceptance, edits, rejection reason, and sign-off identity;
- destination repository, external resource/version IDs, and reconciliation.

### Model governance

- Maintain an approved-model registry and kill switch per use case, tenant,
  care setting, stage, skill, and model version.
- Require offline clinical evaluation before enablement, followed by shadow
  mode, limited pilot, canary rollout, and reversible promotion.
- Measure sensitivity, specificity, calibration, false-negative severity,
  abstention, citation correctness, hallucination, subgroup performance,
  workflow time, and clinician override rate as appropriate.
- Use synthetic or properly governed/de-identified data outside production.
  Never copy the production database into development or CI.
- Complete contracts and provider controls appropriate to the jurisdiction
  before identifiable health data leaves the approved environment.
- Test prompt injection, data exfiltration, poisoning, denial-of-wallet, unsafe
  tools, cross-patient leakage, stale snapshots, and malicious documents.
- Maintain an evidence set, safety case, model card, dataset documentation,
  change log, post-market monitoring plan, and rollback criteria.

Start with low-immediacy, reversible assistance such as chart summarization
with evidence references, missing-information detection, draft documentation,
or report extraction. Avoid autonomous triage, dosing, emergency alerts, image
diagnosis, or final treatment recommendations until intended-use classification
and clinical validation explicitly permit them.

## Health data model and interoperability

- Keep a clean internal domain model while using interoperability resources as
  first-class design inputs.
- Start external integrations with market-appropriate FHIR R4 profiles using
  `Patient`, `Practitioner`, `PractitionerRole`, `Organization`, `Location`,
  `Encounter`, `EpisodeOfCare`, `Observation`, `Condition`, `ServiceRequest`,
  `MedicationRequest`, `DiagnosticReport`, `DocumentReference`, `Consent`,
  `Provenance`, and `AuditEvent` where applicable.
- Use SMART App Launch for user-delegated EHR access and SMART Backend Services
  for system integrations. Request the narrowest supported scopes.
- Maintain an explicit capability/conformance record per adapter. Unsupported
  fields and operations fail closed or require a documented manual workflow.
- Use optimistic concurrency, source version IDs, idempotency keys, and
  reconciliation for external writes. Never use last-write-wins for signed
  clinical content.
- Use standard terminologies appropriate to the market and license: SNOMED CT,
  LOINC, RxNorm or local medication vocabularies, and ICD-10 variants.
- If images enter scope, add a DICOM/DICOMweb boundary and PACS/VNA integration;
  do not send diagnostic images through n8n execution payloads.
- Separate operational audit logs from FHIR `AuditEvent` and `Provenance`.

FHIR supplies exchange and security building blocks, not a complete security
solution. Authentication, authorization, consent enforcement, audit protection,
and safe workflow behavior remain implementation responsibilities.

## Data security and privacy baseline

- Classify data, map every flow, document controller/processor roles, and define
  an explicit legal basis and purpose for each use.
- Data minimization by default: clients, adapters, n8n, and workers receive only
  fields needed for the current task.
- Tenant isolation at every query. Consider PostgreSQL Row Level Security as
  defense in depth while retaining application authorization tests.
- Field- or envelope-encrypt especially sensitive values where the threat model
  requires it. Use KMS-managed keys and separate environments/accounts.
- Append-only audit trail for sign-in, failed access, patient reads, search,
  export, mutation, AI invocation, consent change, privilege change,
  break-glass, repository synchronization, and external write conflict.
- Keep PHI out of URLs, analytics, crash reports, traces, metrics, support
  tools, and routine logs. Redact at the application and telemetry collector.
- Define retention, legal hold, deletion, export, correction, consent
  withdrawal, incident response, breach notification, backup, restore, and
  disaster-recovery procedures before production.
- Backups are encrypted, isolated, access-tested, and restored regularly.
- Treat FHIR/HL7 identifiers, URLs, n8n execution metadata, and object keys as
  potentially sensitive even when they contain no obvious patient name.

Compliance is a product and organizational program, not a property inherited
from Django, an EHR, a container, FHIR, or a model provider.

## n8n: recommended and prohibited uses

### Good n8n use cases

- receive a committed HiPerCare job/outbox event containing an opaque ID;
- invoke a selected HiperHealth stage and route its signed callback;
- scheduled import from an approved EHR/FHIR endpoint;
- operational notifications without unnecessary PHI;
- external CRM, support, billing, and ERP workflows isolated from clinical
  truth;
- long-running non-critical integrations, human approval routing, retry,
  dead-letter handling, and reconciliation.

### Avoid in n8n

- login, session, authorization, tenant, or consent logic;
- authoritative patient, encounter, AI draft, or clinical records;
- direct execution of the HiperHealth Python package in general Code nodes;
- synchronous time-critical clinical decisions;
- unrestricted code, filesystem, community nodes, or outbound HTTP;
- direct browser/mobile webhooks;
- complete charts, Parquet sessions, or raw clinical documents when an opaque
  ID or short-lived reference is sufficient;
- direct final write-back of a model result without a clinician-signed Django
  command.

### Production hardening

- Use PostgreSQL, the documented compatible queue backend, queue mode, and
  separate main/webhook/worker processes for scaled deployments. Pin and test
  all components together.
- Set and protect `N8N_ENCRYPTION_KEY`; all workers must share it. Prefer an
  external secret store where supported.
- Minimize saved success/error payloads and apply aggressive execution pruning.
  n8n history must not become a secondary health-data store.
- Keep binaries and HiperHealth sessions outside n8n; pass short-lived object
  references where unavoidable.
- Enable isolated task runners, SSRF protection, egress restrictions, security
  audits, telemetry controls, node allowlists/exclusions, and workflow timeouts.
- Restrict the editor with SSO/MFA/RBAC, separate editor and webhook ingress,
  and promote reviewed, inactive canonical workflow exports through CI.
- Resolve n8n product licensing before launch. If customers supply credentials,
  access the editor, or receive functionality substantially derived from n8n,
  obtain written confirmation or the appropriate commercial/OEM agreement.

## Software license and service-isolation policy

HiPerCare is proprietary and is not distributed as an open-source application.
Its private source may use dependencies whose licenses have been approved for
in-process use. HiperHealth remains an independently licensed open-source
library; using it does not change the HiPerCare product name or source model.
Separately deployed reciprocal/GNU-licensed services are not automatically
prohibited when they are useful and do not impose terms on the private HiPerCare
programs.

An externally licensed service is acceptable only after review confirms that:

- it runs as a separate process/container and communicates through a documented
  standard or arm's-length protocol such as HTTP, FHIR, HL7, DICOMweb, S3, or
  RESP;
- HiPerCare does not import, link, copy, or embed its code, private APIs, or
  internal data structures;
- the upstream service is used unmodified whenever possible;
- private in-process plugins/modules are not added unless their licensing has
  been separately approved;
- its data, credentials, upgrade path, notices, source availability, and
  distribution obligations are documented;
- the service can be replaced without relicensing the private product core;
- security updates, support status, and operational fitness are acceptable.

Containers are an operational boundary, not by themselves a legal conclusion.
GPL, LGPL, AGPL, MPL, source-available, commercial, terminology/data, model, and
content licenses require separate analysis. AGPL modifications exposed over a
network and any redistribution of container images require particular review.
n8n's Sustainable Use License is a commercial-use question independent of GNU
copyleft analysis.

CI must generate an SBOM for application and container dependencies, scan
direct/transitive licenses, retain upstream notices, and fail on unreviewed
licenses. Maintain an approved-component register recording version, license,
use boundary, modification status, source location, owner, and review date.
This section defines an engineering policy, not a legal conclusion.

## Monorepo layout

```text
hipercare/
├── apps/
│   ├── web/                    # Adaptive React clinician/patient portal
│   └── mobile/                 # Expo / React Native
├── services/
│   ├── core-api/               # Django product core and native repository
│   ├── ai-service/             # FastAPI wrapper around pinned HiperHealth
│   └── n8n/
│       ├── workflows/          # Reviewed, scrubbed, inactive canonical JSON
│       └── README.md           # Promotion, data, credential, and license rules
├── packages/
│   ├── api-client/             # Generated OpenAPI clients
│   ├── contracts/              # OpenAPI, JSON Schema, event, and AI contracts
│   ├── fhir-profiles/          # Selected profiles, examples, validation assets
│   ├── design-tokens/          # Colors, spacing, accessibility tokens
│   ├── clinical-terminology/   # Licensed codes and mappings
│   └── test-fixtures/          # Synthetic data only
├── infra/
│   ├── compose/
│   │   ├── base.yaml
│   │   ├── development.yaml
│   │   ├── test.yaml
│   │   ├── ci.yaml
│   │   ├── staging.yaml
│   │   └── production.yaml
│   ├── terraform/              # Cloud, network, KMS, database, storage
│   └── policies/               # Authorization, security, license policy
├── env/
│   ├── development.env.example
│   ├── test.env.example
│   ├── ci.env.example
│   ├── staging.env.example     # Names/references, never secret values
│   └── production.env.example
├── docs/
│   ├── adr/                    # Architecture and backend-selection decisions
│   ├── threat-models/
│   ├── data-flows/
│   ├── clinical-safety/
│   ├── interoperability/
│   ├── licenses/
│   └── runbooks/
├── .github/workflows/
├── .sugar.yaml
├── pnpm-workspace.yaml
└── README.md
```

Use `pnpm` workspaces for TypeScript and `uv` for Python. Generate TypeScript
clients from Django's versioned OpenAPI schema rather than hand-maintaining
duplicate request/response types. Share contracts and design tokens, not the
entire web component tree, between web and native. Clinical repository adapters
belong behind Django service interfaces; do not expose vendor-specific schemas
through the public client API.

### Sugar and deployment profiles

Sugar centralizes Compose paths, environment files, service selection, and
operator commands. Keep two concepts distinct:

- **environment profile:** development, test, CI, staging, production;
- **product/deployment profile:** Native, Connected, and the approved
  physician/clinic/hospital capabilities stored in application configuration.

Do not use a Compose profile as the clinical authorization mechanism.

```yaml
backend: compose
defaults:
  profile: "${{ env.HIPERCARE_ENV }}"
  project-name: "hipercare-${{ env.HIPERCARE_ENV }}"

profiles:
  development:
    config-path:
      - infra/compose/base.yaml
      - infra/compose/development.yaml
    env-file: env/development.env
    services:
      default: [edge, web, core-api, ai-service, postgres, queue, n8n]
      available:
        - name: edge
        - name: web
        - name: core-api
        - name: ai-service
        - name: postgres
        - name: queue
        - name: object-store
        - name: n8n
        - name: mock-fhir
        - name: mailpit

  test:
    config-path: [infra/compose/base.yaml, infra/compose/test.yaml]
    env-file: env/test.env

  ci:
    config-path: [infra/compose/base.yaml, infra/compose/ci.yaml]
    env-file: env/ci.env

  staging:
    config-path: [infra/compose/base.yaml, infra/compose/staging.yaml]
    env-file: env/staging.env

  production:
    config-path: [infra/compose/base.yaml, infra/compose/production.yaml]
    env-file: env/production.env
```

An optional EHR, ERP, LIS, PACS, or object-store service is added only by its
approved deployment overlay and is never a default dependency of every profile.
Use Sugar for a consistent local/operator interface. Deploy the same immutable
images through an appropriate managed container platform for production systems
that require stronger availability, isolation, and scaling.

## Environment policy

| Environment | Data | Access | Deployment |
| --- | --- | --- | --- |
| Development | Synthetic only | Developer local | Mutable local images allowed |
| Test | Generated fixtures | Automated tests | Ephemeral |
| CI | Synthetic, isolated per run | CI service identity | Pinned ephemeral dependencies |
| Staging | Synthetic or explicitly governed test cohort | Restricted, production-like | Immutable signed images |
| Production | Live health data | Least privilege, MFA, audited | Approvals, immutable images, rollback |

No environment shares databases, buckets, encryption keys, identity clients,
n8n credentials, EHR service accounts, model API keys, or network trust with
another environment. Native and Connected integration tests use synthetic EHR
sandboxes or local mocks; CI never calls a live clinical system.

## Delivery and operations

- Protect the main branch and require code-owner review for security, clinical
  logic, repository adapters, migrations, HiperHealth skills, workflows, and
  infrastructure.
- CI gates: lint/typecheck, unit/integration/contract/E2E tests, migrations,
  secret scan, SAST, dependency/license scan, container scan, SBOM, image
  signing, FHIR validation, and adapter conformance tests.
- Use short-lived deployment identity through OIDC, not stored long-lived cloud
  credentials.
- Deploy database changes with expand/migrate/contract discipline and tested
  rollback/forward recovery.
- Use flags for capabilities, adapters, AI stages, skills, and model versions.
  Flags cannot bypass authorization, licensing approval, or safety validation.
- Instrument with OpenTelemetry but allowlist attributes and redact before
  export. Correlation IDs must not contain patient identifiers.
- Define SLOs for API availability, job latency, external EHR reconciliation,
  recovery point/time, and integration backlog. Clinical safety alerts have
  separate ownership from infrastructure alerts.
- Test backup restore and external-repository reconciliation. A successful
  HiPerCare restore must not overwrite a newer external chart.

## Suggested delivery sequence

### Phase 0 — intended use, boundaries, hazards, and data map

- Obtain clinical/regulatory approval for the accepted adult outpatient
  dyspepsia documentation intended-use statement and exclusions.
- Determine the United States and Bolivian classification, regulatory, privacy,
  and operating-entity obligations for the exact function.
- Formalize the selected Connected pilot and OpenEMR 8.2.0 adapter profile.
- Create the data-flow diagram, threat model, privacy assessment, hazard
  analysis, vendor/service register, license-boundary register, and retention
  schedule.
- Approve the production identity provider and hosting region, obtain required
  vendor agreements, and obtain written n8n terms confirmation for the exact
  delivery model.

### Phase 1 — adaptive secure platform foundation

- Monorepo, Sugar environment profiles, CI, edge routing, identity,
  organizations/facilities, capability registry, RBAC/ABAC, audit, PostgreSQL,
  object storage, secrets, backups, synthetic fixtures, and mock FHIR service.
- Define repository contracts and implement Native Django plus conformance tests
  before a vendor adapter.
- No LLM feature until authorization, audit, tenant/patient-boundary, and
  repository-conflict tests pass.

### Phase 2 — non-AI encounter workflow

- Implement the selected outpatient encounter end to end against the repository
  contract with clinician signature, correction/addendum behavior,
  accessibility, audit, and restore.
- Run the workflow first against the synthetic FHIR adapter, then implement the
  selected OpenEMR 8.2.0 adapter and its authorization, source/version,
  write-conflict, retry, duplicate, and reconciliation tests.
- Demonstrate capability-driven solo and clinic workspaces without code forks.

### Phase 3 — HiperHealth assistance pilot

- Wrap a pinned HiperHealth version in the private service and implement one
  low-risk stage such as extraction or source-linked draft documentation.
- Add immutable snapshots, n8n job envelope, structured schema, deterministic
  validation, clinician accept/edit/reject, provenance, and kill switch.
- Complete offline evaluation and prompt/document attack testing, then shadow
  mode, limited clinician pilot, and monitored canary.
- Record edits and rejections for evaluation; do not silently train on them.

### Phase 4 — Connected EHR and clinical integrations

- Promote the selected SMART/FHIR or vendor adapter, scoped service identities,
  dead-letter/reconciliation, and operational runbooks.
- Add laboratory, ERP, notification, or PACS integrations only when the chosen
  workflow requires them.
- Harden n8n queue mode and workflow promotion; complete penetration testing,
  disaster-recovery exercise, and regulatory/security evidence package.

### Phase 5 — broader care settings

- Add clinic and hospital-connected capabilities from observed workflow needs,
  not from a generic feature checklist.
- Treat every native inpatient, nursing, pharmacy, laboratory, imaging, or
  medication-administration module as a separately scoped safety project.
- Do not claim native hospital-system equivalence until the required workflows,
  resilience, integrations, validation, and jurisdictional obligations are met.

## Confirmed pilot direction and user actions required

The product owner accepted this first-pilot direction on 18 August 2026; ADR
0007 records the complete boundary:

1. One country-neutral core with versioned Bolivia and United States packs.
2. A bounded adult outpatient dyspepsia/suspected-gastritis documentation
   workflow for licensed clinicians. It collects structured history, presents a
   clinician-authored checklist, identifies missing information, and produces a
   source-linked draft note; it does not diagnose, triage, prescribe, determine
   treatment, or replace judgment.
3. Connected mode, with OpenEMR 8.2.0 as the first target system of record and
   no direct database integration. Odoo may be evaluated later as an
   operational ERP, not as the first EHR.
4. Simultaneous web and mobile delivery, with mobile offline clinical storage
   disabled initially.
5. One clinic organization per country deployment, with independent data,
   keys, backups, credentials, and audit boundaries.
6. Identifiable health data denied to external model providers by default;
   approved deterministic de-identification occurs locally.
7. Private Celery/RabbitMQ selected for internal application execution and
   self-hosted n8n selected for external integration choreography. Both handle
   opaque HiPerCare-controlled job envelopes only and cannot own clinical
   truth, run HiperHealth outside the AI service, or make autonomous health
   decisions.
8. Service isolation and exact license/terms review remain mandatory.

No further product choice is required to design the pilot contracts. The
following owner actions still block clinical activation or production health
data:

1. Identify each operating legal entity, participating clinic, and accountable
   privacy, security, clinical-safety, and licensing reviewer.
2. Approve a region for each deployment. US ePHI requires an applicable cloud
   BAA; obtain one from Hetzner or use an approved provider that will execute
   it.
3. Select the production identity provider and workforce-access lifecycle.
4. Obtain written n8n confirmation for the exact self-hosted commercial
   delivery model and record the applicable license and acceptable-use terms.
5. Approve the exact OpenEMR deployment, security/support ownership, API/FHIR
   conformance target, license, and notices.
6. Complete US and Bolivian legal/privacy review, retention, data map, purpose
   and consent, transfers/residency, incident duties, and vendor agreements.
7. Name a clinical safety owner and approve the intended use, country-specific
   content, hazard analysis, offline evaluation, human factors, kill switch,
   rollout, monitoring, and residual risk.
8. If identifiable health data may ever reach an external model, separately
   approve the provider contract/BAA, eligible service and retention mode, and
   revised privacy/security evidence before enabling it.

## Primary references

- [HiperHealth library](https://github.com/hiperhealth/hiperhealth)
- [Sugar repository](https://github.com/sugar-org/sugar/) and
  [sample `.sugar.yaml`](https://github.com/sugar-org/sugar/blob/main/.sugar.yaml)
- [n8n queue mode](https://docs.n8n.io/deploy/host-n8n/configure-n8n/scaling/enable-queue-mode),
  [credential encryption](https://docs.n8n.io/deploy/host-n8n/configure-n8n/basic-configuration/configuration-examples/set-a-custom-encryption-key),
  [SSRF protection](https://docs.n8n.io/deploy/host-n8n/configure-n8n/security/enable-ssrf-protection),
  [license-use guidance](https://support.n8n.io/article/can-i-use-your-license-for-my-use-case),
  and [Customer Acceptable Use Policy](https://n8n.io/legal/customer-acceptable-use-policy/)
- [HL7 FHIR R4](https://hl7.org/fhir/R4/),
  [FHIR security and privacy](https://hl7.org/fhir/R4/security.html), and
  [SMART App Launch](https://hl7.org/fhir/smart-app-launch/)
- [OpenEMR releases](https://www.open-emr.org/releases/),
  [OpenEMR 8 API](https://www.open-emr.org/wiki/index.php/OpenEMR_8.0.0_API),
  [OpenEMR licensing FAQ](https://www.open-emr.org/wiki/index.php/FAQ),
  [OpenMRS FHIR implementation guide](https://fhir.openmrs.org/),
  [Bahmni component architecture](https://bahmni.atlassian.net/wiki/spaces/BAH/pages/61997323/Bahmni%20Online%20Demo),
  and [GNU Health FHIR usage](https://docs.gnuhealth.org/his/techguide/fhir/usage.html)
- [Medplum FHIR datastore](https://www.medplum.com/docs/fhir-datastore) and
  [HAPI FHIR JPA server](https://hapifhir.io/hapi-fhir/docs/server_jpa/introduction.html)
- [GNU license FAQ on aggregation and containers](https://www.gnu.org/licenses/gpl-faq.en.html)
  and [GNU AGPL network-use explanation](https://www.gnu.org/licenses/why-affero-gpl.html)
- [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)
  and [OWASP session management guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [OAuth 2.0 for Native Apps, RFC 8252](https://datatracker.ietf.org/doc/html/rfc8252)
  and [OAuth 2.0 Security Best Current Practice, RFC 9700](https://datatracker.ietf.org/doc/rfc9700/)
- [HHS HIPAA Security Rule summary](https://www.hhs.gov/hipaa/for-professionals/security/laws-regulations/index.html)
- [HHS cloud-computing guidance](https://www.hhs.gov/hipaa/for-professionals/special-topics/health-information-technology/cloud-computing/index.html)
  and [HHS de-identification guidance](https://www.hhs.gov/hipaa/for-professionals/special-topics/de-identification/index.html)
- [Bolivia AGETIC digital and personal-data legal overview](https://agetic.gob.bo/sites/default/files/2025-06/bolivia_digital.pdf),
  [Bolivian Ministry of Health cybersecurity and clinical-confidentiality overview](https://minsalud.gob.bo/9215-ciberseguridad-en-el-sector-salud),
  and [Bolivian Medical Practice Law 3131](https://www.lexivox.org/norms/BO-L-3131.xhtml)
- [Hetzner data-protection and DPA guidance](https://docs.hetzner.com/general/company-and-policy/data-protection-at-hetzner/)
- [OpenAI API BAA guidance](https://help.openai.com/en/articles/8660679-how-can-i-get-a-business-associate)
  and [HIPAA-eligible services and retention guidance](https://help.openai.com/en/articles/20001069-hipaa-eligible-products-and-functionality)
- [FDA Clinical Decision Support Software final guidance, January 2026](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
  and [Generative AI Profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)
- [OpenTelemetry handling sensitive data](https://opentelemetry.io/docs/security/handling-sensitive-data/)
- [React Native: start a new project with Expo](https://reactnative.dev/docs/environment-setup)

This blueprint is engineering guidance, not legal, regulatory, or clinical
advice. Qualified clinical safety, privacy, security, regulatory, and licensing
professionals must review the intended use, jurisdictions, third-party service
boundaries, and pilot evidence before production clinical use.


-------

UPDATE: New Architecture Proposal

Celery will become the application’s asynchronous execution layer between Django and the AI/document-processing services. n8n remains dedicated to external integrations.

## Celery integration plan

### Phase 1 — Infrastructure

Add these services to the Sugar-managed development stack:

* RabbitMQ as Celery’s broker.
* Celery worker using the Django application image.
* Optional Celery Beat service, disabled initially.
* Private Flower instance for development diagnostics only.

Production decisions:

* Use RabbitMQ quorum queues with durable messages.
* Do not expose RabbitMQ, workers, or Flower publicly.
* Keep n8n’s Redis infrastructure separate from Celery.
* Store authoritative job state in PostgreSQL—not Celery’s result backend.

### Phase 2 — Django integration

Add Celery inside the Django service:

```text
services/api/
├── config/
│   ├── celery.py
│   └── settings/
├── apps/
│   ├── jobs/
│   │   ├── models.py
│   │   ├── services.py
│   │   └── tasks.py
│   ├── ai/
│   │   └── tasks.py
│   ├── documents/
│   │   └── tasks.py
│   └── notifications/
│       └── tasks.py
```

Create an `AsyncJob` model containing:

* UUID
* tenant and requesting user
* job type and status
* progress percentage
* idempotency key
* correlation ID
* timestamps
* retry/error classification
* input and output references
* clinician-review state

Recommended states:

```text
queued → running → succeeded
                 → failed
                 → cancelled
                 → needs_review
```

### Phase 3 — Reliable dispatch

Implement a job-dispatch service rather than calling `.delay()` throughout the codebase.

The service should:

1. Authorize the request.
2. Create the database job record.
3. Commit the transaction.
4. Publish the Celery task using `transaction.on_commit()`.
5. Eventually migrate to a transactional outbox if stronger delivery guarantees are required.

Celery messages should contain identifiers only:

```json
{
  "job_id": "uuid",
  "tenant_id": "uuid",
  "correlation_id": "uuid"
}
```

Do not place patient records, prompts, documents, model responses, tokens, or credentials in broker messages.

### Phase 4 — Queue separation

| Queue            | Purpose                        | Worker characteristics            |
| ---------------- | ------------------------------ | --------------------------------- |
| `ai_interactive` | Clinician-requested analysis   | High priority, strict concurrency |
| `documents`      | OCR and document extraction    | Memory-limited                    |
| `embeddings`     | RAG indexing                   | Batch-oriented, rate-limited      |
| `notifications`  | Email and push notifications   | High concurrency                  |
| `maintenance`    | Cleanup and internal schedules | Low priority                      |

Run dedicated workers for AI and document queues. This prevents large uploads or embedding jobs from delaying interactive clinician requests.

### Phase 5 — Task safety standards

Every task must have:

* Idempotent behavior.
* Explicit network timeouts.
* Bounded retries with exponential backoff and jitter.
* Maximum execution time.
* Tenant validation when loading data.
* Structured audit events.
* Cancellation checks between processing stages.
* Safe error messages that exclude PHI.
* A dead-letter or terminal-failure procedure.

External side effects—emails, EHR writes, notifications—must use idempotency keys to prevent duplicates after retries.

### Phase 6 — API and frontend

Add Django endpoints such as:

```text
POST   /api/v1/analysis-jobs
GET    /api/v1/jobs/{job_id}
POST   /api/v1/jobs/{job_id}/cancel
POST   /api/v1/jobs/{job_id}/retry
POST   /api/v1/analysis-jobs/{job_id}/review
```

Return `202 Accepted` when work is queued:

```json
{
  "job_id": "uuid",
  "status": "queued",
  "status_url": "/api/v1/jobs/uuid"
}
```

Initially, the frontend can poll the status endpoint. Add Server-Sent Events later if faster progress updates are valuable.

### Phase 7 — AI execution

The Celery AI task should:

1. Load authorized inputs using the job ID.
2. Create a sanitized request for the FastAPI AI service.
3. Record model, prompt-template, knowledge-base and policy versions.
4. Validate structured model output.
5. Save the output as a draft.
6. Set the job to `needs_review`.
7. Notify the requesting clinician.

Celery workers should not directly approve or commit AI-generated conclusions into the clinical record.

### Phase 8 — n8n boundary

Keep these in n8n:

* Partner and EHR connectors.
* Non-clinical notifications.
* Import/export coordination.
* Administrative approval workflows.
* Low-code operational automations.

Django should trigger n8n through authenticated private endpoints. n8n must call documented Django service APIs rather than directly modifying clinical database tables.

Scheduling ownership:

* Application maintenance: Celery Beat.
* External integration schedules: n8n.
* ML training and large historical pipelines: future Airflow.

### Phase 9 — Testing and observability

Add:

* Unit tests with mocked Celery dispatch.
* Integration tests using a real RabbitMQ container.
* Worker-crash and task-redelivery tests.
* Duplicate-delivery/idempotency tests.
* Tenant-isolation tests.
* AI-provider timeout and rate-limit tests.
* Queue depth, runtime, retry and failure metrics.
* Alerts for stuck jobs and increasing queue latency.
* Correlation IDs across Django, Celery and the AI service.

Avoid relying exclusively on Celery eager mode because it does not reproduce real broker and worker behavior.

### Rollout order

1. Add RabbitMQ and one Celery worker.
2. Implement `AsyncJob` and centralized dispatch.
3. Migrate one low-risk workload, such as document text extraction.
4. Add monitoring and failure recovery.
5. Migrate AI analysis.
6. Add separate queues and workers.
7. Introduce Celery Beat only when needed.
8. Load-test and complete the security review before production.

The first milestone is complete when Django can accept a document-processing request, return `202`, process it through Celery, expose progress, safely retry failures, and produce no PHI in RabbitMQ or worker logs.
