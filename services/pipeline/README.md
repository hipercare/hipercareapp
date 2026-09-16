# Private Pipeline composition

`api/` owns HiPerCare product state, capabilities, AsyncJob/drafts/review and its
own database. `worker/` is the restricted non-HTTP Celery/HiperHealth package,
without clinical/model tasks, chart credentials or default provider egress.
The existing `hipercare` / `hipercare_core` / `hipercare_ai_worker` namespaces and
job/health/OpenAPI contracts remain stable while source paths change.

Never import EHRFire ORM models or share its database credentials. Future chart
snapshots/proposals require versioned authenticated EHRFire APIs. M06 provides
a default-denied snapshot boundary; no live authenticator/transport or promotion
route is selected. M08 adds an opt-in fixed-data no-model lifecycle and review
API, not a clinical workflow. See [the operational guide](api/docs/synthetic-pipelines.md).
M01 Docker and exact dependency acceptance remain open; see the validation record.
