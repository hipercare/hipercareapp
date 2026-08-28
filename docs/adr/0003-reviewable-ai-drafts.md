# ADR 0003: AI output is a versioned, reviewable draft

- Status: accepted
- Date: 2026-08-18

## Decision

Model output must match a versioned structured contract, pass deterministic validators, and be
stored as an `AIRecommendation` draft with input, model, prompt, evidence, and validator
provenance. Only an authenticated reviewer action may accept or reject a draft.

## Consequences

- Model calls and use cases are disabled by default and fail closed.
- Hidden model reasoning is neither requested for storage nor exposed.
- A model cannot place an order, prescribe, message a patient, or mutate a signed chart.
- The first model-backed use case requires a separately approved intended-use statement,
  evaluation protocol, threat review, safety case, and kill switch.
