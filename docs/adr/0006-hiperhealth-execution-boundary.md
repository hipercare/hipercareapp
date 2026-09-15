# ADR 0006: HiperHealth execution boundary

- Status: Superseded by ADR 0010; dependency and safety isolation remain, but a restricted Celery worker replaces FastAPI
- Date: 2026-08-18

## Context

HiperHealth is the key open-source Python library for the future medical encounter pipeline. It is not
an EHR, authorization layer, workflow database, or the product itself. Its native and model
dependencies need a different release and egress boundary from the Django API.

## Decision

- The private `ai-service` image pins `hiperhealth==0.7.0` and owns its native OCR/MIME dependencies.
- n8n can carry only the versioned opaque stage envelope: job ID, permitted stage, pipeline version,
  idempotency key, and fixed internal callback route. It cannot import HiperHealth or receive the
  clinical snapshot.
- The AI service contains a narrow `HiperHealthExecutor`; it uses only the built-in pinned runner and
  does not dynamically install skill channels.
- Runtime and envelope inspection endpoints require service authentication. Execution remains
  disabled unless the environment has explicit stage and pipeline-version allowlists.
- The current foundation validates envelopes but deliberately does not expose an execution endpoint.
  That endpoint requires the approved first use case, short-lived snapshot grant, immutable manifest,
  signed callback, result schema, deterministic validators, evaluation, and kill switch.
- HiperHealth output is always input to a versioned `AIRecommendation` draft with runtime, pipeline,
  skill, evidence, model, validator, and review provenance. It cannot write a clinical repository.

## Consequences

- Application liveness never depends on an enabled model provider.
- A missing or mismatched HiperHealth runtime fails envelope validation closed.
- Parquet sessions, when introduced, are encrypted derived artifacts with retention and hashes; they
  are never the chart or n8n execution data.
