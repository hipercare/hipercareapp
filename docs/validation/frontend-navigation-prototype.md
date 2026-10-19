# Frontend navigation prototype

## Scope

The frontend-only request is implemented in `apps/web`, using the existing React,
TypeScript, Vite and React Router dependencies. `/` now opens a synthetic workspace
rather than the API-health foundation page. No backend, DevOps, API schema,
dependency lock, database, mobile or `apps/ehrfire-web` changes are included.
The web app's TypeScript configuration now explicitly selects `react-jsx`, which
was missing from the existing frontend typecheck configuration.

`PLAN.md` specifies capabilities and journeys, not an exhaustive screen inventory.
`apps/web/src/prototype/navigation.ts` maps these into **42 concrete entry points**.
The `/help` directory exposes that mapping inside the prototype. Patient record
sections work for all six invented patients; four encounter details and two
pipeline runs are linked from the directories. Unknown records and paths render
a not-found screen rather than silently selecting a patient or redirecting home.

## Screen coverage

| Plan area               | Routes and presentation                                                                                                                         |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| §19 / M07-T15           | `/`, `/welcome`, `/patients`, `/appointments`, `/encounters`, `/encounters/:encounterId`                                                        |
| §4 / §9 / M07-T15       | `/patients/:patientId` with overview, encounters, observations, conditions, allergies, procedures, documents and history sections; `/documents` |
| §9 / M09-T01–T02        | Patient diagnostics, medications and care-plan sections, explicitly deferred and unavailable for clinical actions                               |
| §11.3–11.11 / M07-T16   | `/patient-portal` with sharing/grants, representatives, contributions, amendments and access-history screens                                    |
| §11.4–11.10             | `/governance`, `/governance/emergency`; emergency access cannot be activated                                                                    |
| M08-T02–T09             | `/pipelines`, `/pipelines/definitions`, definition detail, run detail, `/reviews` and individual review screens                                 |
| §9 / §11.5              | `/organization`, team/roles and locations                                                                                                       |
| §11.11                  | `/activity` and patient version-history/provenance views                                                                                        |
| §8–10                   | `/interoperability`: all 28 resource types listed in §9, grouped by scope; not a support/conformance claim                                      |
| M09 / §13               | `/operations`, `/settings`: unconnected service/readiness layouts and local display preferences                                                 |
| Retained simulations    | `/demo/governance` and `/demo/pipeline` remain disconnected; their local reset controls remain available                                        |
| Coverage and boundaries | `/help` with links to every catalog entry point                                                                                                 |

## Local interactions

- Patient text search and care-team filters; no search term is put into a URL.
- Encounter check-in/completion updates the schedule and dashboard in memory.
- A fixed non-clinical note can be checked, simulated as final and amended by
  appending versions. Stale or finalized edits cannot overwrite prior versions.
  This is not a signature or durable immutable backend history.
- Document metadata preview has no file input, binary or download.
- Pipeline generation produces a fixed checklist. Explicit simulated accept,
  fixed edit or reject requires a confirmation checkbox. Review is terminal,
  revision-bound, and unavailable after simulated revocation. Promotion stays
  blocked; no clinical proposal transport exists.
- Fixed patient contribution/amendment request previews never change notes.
- The dashboard, run list, review queue and operations illustration share local
  state. Activity is clearly labeled local walkthrough history, not audit.
- Content density and an explicit reset work in memory. Reload clears the
  workspace. The retained standalone simulations additionally reset when their
  screens unmount; neither represents a stored grant or job.

Responsive navigation, native links, active-route indicators, labeled controls,
a skip link, route-change focus, visible keyboard focus, live status feedback,
table captions and reduced-motion styling are provided. These are source
features, not browser accessibility or human-factors acceptance.

## Boundaries

All records, references and roles are invented. There is no real identity,
authorization, consent, clinical decision, chart content, prescribing, ordering,
model call, upload, export, notification, browser persistence or analytics.
Deferred capabilities are layout previews with clear explanations. No new service
or production activation follows from being able to navigate these screens.

The pre-existing `/synthetic-runs/:runId/review` route is retained outside the
prototype shell and is not linked by the prototype. It remains an **API consumer**
requiring the existing authorized session and explicitly enabled synthetic
backend. Local Vite API forwarding additionally requires the opt-in below; the
flag neither starts the backend nor grants authorization. Its session/CSRF
behavior is unchanged. The other routes neither fetch
API health nor need a running backend. Vite development tooling still uses its
normal local asset/HMR transport; “disconnected” describes application services.

## Run locally

With the existing workspace dependencies installed:

```bash
conda activate hipercare
pnpm dev:web
```

Open `http://localhost:3000/`, then `/help` for the screen directory. Vite supplies
SPA fallback for frontend routes and reloads. Any future static deployment needs
its own SPA fallback, but no deployment configuration or publication is included.

### Standalone API behavior and optional backend forwarding

Vite development and preview have **no API proxy by default**. Requests to `/api`
or its descendants, including `/api/config`, `/api/status`, `/api/trpc` and
`/api/auth/get-session`, return a local JSON **404** with
`error: "api_proxy_disabled"` and `Cache-Control: no-store`. No backend is contacted,
no request content is reflected, and no mock authentication/configuration success
or HTML SPA response is returned. Ordinary pages, assets and Vite HMR are unaffected.
These reported endpoints are not used by the prototype; the guard does not identify
or remove the unrelated client initiating them.

To use the retained authorized synthetic review page later, explicitly opt in
when starting Vite, with the separately configured backend already available:

```bash
conda activate hipercare
HIPERCARE_DEV_API_PROXY=1 pnpm dev:web
```

Only the exact value `1` enables forwarding to `http://localhost:8000`, preserving
`changeOrigin: false` and the existing same-origin session/CSRF behavior. This is
a shell-only Vite configuration setting: do not use a `VITE_*` flag or put it in an
env file. Restart Vite after changing it. Unset the variable (or set it to `0`)
to return to standalone mode. `pnpm --filter @hipercare/web preview` observes the
same opt-in when it starts; the setting is not baked into the built frontend.
An enabled proxy still needs its real backend; connection failures are not hidden
or converted into successful fake data.

### Native file-watcher limit workaround

If Vite reports `ENOSPC` from `fs.watch`, the installed watcher supports polling
without changing kernel limits or installing anything:

```bash
conda activate hipercare
CHOKIDAR_USEPOLLING=true CHOKIDAR_INTERVAL=1000 pnpm dev:web
```

Polling uses more CPU and checks text-file changes approximately once per second.
It is optional and independent of API proxying. This change does not modify system
limits or force polling for other developers.

## Validation evidence and limits

Using the active Conda `hipercare` environment and existing installed Node
24.21.0, pnpm 11.22.0, Vite 8.3.0 and Vitest 4.1.11:

- `pnpm --filter @hipercare/web typecheck`: passed.
- `pnpm --filter @hipercare/web test`: **70 Vitest tests and 9 direct Node checks
  passed**, with the writable temporary-directory adjustment below.
- `pnpm --filter @hipercare/web build`: passed (`tsc --noEmit` and Vite build).
- Focused Prettier check and `git diff --check`: passed.

The new tests server-render every catalog route without a QueryClient provider,
crawl rendered internal links, render every patient section, reject unknown IDs,
check active navigation and landmarks, enforce a source-level no-I/O/persistence
boundary and exercise filters and state transitions. Existing API-client consumer
tests use mocked transports. These are **not** browser click/E2E, authorization,
keyboard/screen-reader, screenshot or runtime acceptance evidence.

The default Vitest temporary path failed in this restricted environment with
`ENOENT` under `/tmp`. Rerunning with a workspace-local ignored temporary directory
passed, without installing dependencies or altering the test runner:

```bash
conda activate hipercare
mkdir -p .cache/frontend-prototype-tmp
TMPDIR="$PWD/.cache/frontend-prototype-tmp" pnpm --filter @hipercare/web test
```

Live preview could not run: the development server returned `listen EPERM` on
`0.0.0.0:3000`, and the localhost readiness request returned `connect EPERM`.
No successful HTTP/deep-link browser check is claimed. Browser tooling was also
not present. Responsive appearance, browser navigation/back-forward behavior,
focus, accessibility and human-factors review remain open. Docker was not run;
backend/clinical/production acceptance and full clean-install reproducibility
remain outside this frontend-only validation.

### 2026-10-19 — Opt-in proxy follow-up

- Typecheck and Vite build pass with the updated frontend configuration.
- Full web validation passes: **97 Vitest tests and 9 direct Node checks**,
  using the same workspace-local temporary directory described above.
- The 27 added checks cover absent/invalid opt-in values, exact `1` forwarding,
  same-origin target preservation, both dev/preview guard registrations, the
  reported API URLs, no-store JSON errors, POST/HEAD behavior and ordinary
  page/asset/HMR pass-through. The retained synthetic review page remains a
  frontend route, not a proxy route.
- Focused Prettier and `git diff --check` pass. No dependencies were installed.
- These are configuration and middleware tests with unconnected Node request/
  response objects. Live socket, browser and real backend proxy integration were
  not exercised; the earlier runtime limitations are not closed by these tests.
