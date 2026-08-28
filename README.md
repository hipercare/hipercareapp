# HiPerCare

HiPerCare is a proprietary, security-first product for adaptable clinician workflows and reviewable
clinical decision support. It can run in **Native** mode with a Django clinical repository or in
**Connected** mode with a selected external EHR as clinical truth. The repository implements the
Phase 1 foundation in [`PLAN.md`](PLAN.md); it does not yet enable a clinical or model-powered use
case.

See [`docs/implementation-status.md`](docs/implementation-status.md) for the exact implemented and
deliberately gated scope.

[HiperHealth](https://github.com/hiperhealth/hiperhealth) is the separate open-source Python library
used inside HiPerCare's private AI execution service. It is a dependency, not the application or
hosted-service name.

## Repository

- `apps/web` — React 19, TypeScript, Vite clinician web foundation.
- `apps/mobile` — Expo/React Native mobile foundation with offline PHI disabled.
- `services/core-api` — Django/DRF product core, adaptive capabilities, organization hierarchy,
  Native/Connected repository boundary, audit, authoritative Celery jobs, external-integration
  outbox, and AI draft provenance.
- `services/ai-service` — private FastAPI boundary around pinned HiperHealth 0.7.0; stage execution
  and model calls fail closed and are disabled by default.
- `services/n8n` — reviewed, inactive, credential-free external-integration exports.
- `packages` — generated API client, contracts, design tokens, terminology boundary, and synthetic
  fixtures.
- `infra` — Sugar-selected Compose environments and container builds.
- `docs` — ADRs, threat models, data flows, clinical safety records, and runbooks.

## Prerequisites

- Node.js 24 LTS and pnpm 11.22
- Python 3.14 and uv 0.8.22+
- Docker Engine 27+ and Compose 2.32+
- `containers-sugar==1.19.2`

The included `conda.yaml` installs the host toolchain. No environment shares data, credentials, or
network trust with another environment.

## Bootstrap

```bash
conda env update -f conda.yaml
conda activate hipercare
scripts/bootstrap-dev.sh
scripts/bootstrap-dev.sh --start
```

The script creates ignored `env/development.env` from synthetic defaults, installs declared
dependencies, validates Compose, and optionally starts the local stack. It never creates or imports
patient data. After startup, the same-origin web/API edge is at `http://localhost:3000`.

Useful commands:

```bash
scripts/check.sh
scripts/compose-config.sh
sugar --profile development compose ps
sugar --profile development compose logs --services core-api --options="--tail=200"
sugar --profile development compose down
```

## Safety state

- No clinical workflow is enabled.
- No HiperHealth stage or model adapter is enabled, and no provider key is configured.
- Organizations without an active deployment configuration receive no capabilities. Native Django
  and exact `us`/`bo` foundation-pack pins implement the initial repository contract. The disabled
  OpenEMR 8.2/FHIR R4 boundary can run only through a network-free synthetic transport; no live EHR
  client exists.
- The identity-provider container is an optional local development aid, not a production identity
  decision.
- The non-clinical API foundation exposes liveness, readiness, authenticated current-user context,
  and the synthetic-only asynchronous job lifecycle described below. No patient or encounter API
  exists.
- Authenticated synthetic document-job create/status/cancel/retry APIs exercise private Celery and
  RabbitMQ delivery without loading documents. They accept only synthetic opaque references and
  finish in a review-required state; staging and production deny creation.
- AI recommendation records are drafts with provenance and require an explicit reviewer before a
  decision state.
- The n8n job/callback contracts and inactive external-integration skeleton carry opaque lifecycle
  metadata only. There is no dispatcher, signed callback ingress, or active workflow. n8n does not
  run internal AI or document jobs.

The first-pilot product direction is recorded in
[`ADR 0007`](docs/adr/0007-first-connected-pilot.md). Before adding clinical behavior, complete
the owner and reviewer actions in
[`docs/clinical-safety/open-decisions.md`](docs/clinical-safety/open-decisions.md), approve the
intended-use statement and hazard analysis, and add object- and field-level authorization tests.

## License and clinical notice

HiPerCare is proprietary and is not offered as open-source software. Third-party dependencies and
isolated services retain their own licenses; see the service-boundary ADR and third-party register.
This scaffold is engineering work, not medical, legal, or regulatory advice, and is not approved for
production health data or clinical use.
