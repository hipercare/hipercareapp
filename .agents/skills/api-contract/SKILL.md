---
name: api-contract
description: >
  How to add or change API endpoints in this repo. Use when adding a new route,
  changing a request/response shape, or regenerating the TypeScript client.
---

# API Contract

**Use whenever an API endpoint is added, changed, or removed — in either
backend.** Apply [minimal-change](../minimal-change/SKILL.md) and
[architecture](../architecture/SKILL.md) first.

## The contract is the source of truth

The OpenAPI contract lives at:

```
packages/contracts/openapi/hipercare-core-v1.yaml
```

**Update the contract before writing the Django view.** Both the frontend
(TypeScript client) and backend (DRF serializers/views) are built from this
contract. If they diverge, the contract wins.

## Steps

### Adding a new Pipeline API endpoint

1. **Add the path and schema to `hipercare-core-v1.yaml`.**
   Define the request body schema, response schema, security requirement
   (`cookieAuth`), and all relevant HTTP status codes (400, 401, 403, 429, 503
   are standard — see existing entries for the pattern).

2. **Validate the YAML.**

   ```bash
   bash scripts/check-openapi.sh
   # or
   python scripts/validate-contracts.py
   ```

3. **Regenerate the TypeScript client.**

   ```bash
   pnpm generate:contracts
   # This runs: scripts/export-openapi.sh && pnpm --filter @hipercare/api-client generate
   ```

   Commit the generated changes in `packages/api-client/src/` together with
   the contract change — never separately.

4. **Write the Django view and serializer.**
   - View goes in `services/pipeline/api/src/hipercare/<app>/views.py`
   - Serializer goes in `services/pipeline/api/src/hipercare/<app>/serializers.py`
   - Register the URL in `services/pipeline/api/src/hipercare_core/urls.py`
   - Follow the thin-controller pattern: views call service functions, not ORM
     directly

5. **Write a test.**
   ```bash
   # Verify the endpoint against the contract
   python -m pytest services/pipeline/api/tests/test_ehrfire_contract.py -x
   # Full Pipeline suite
   python -m pytest services/pipeline/api/tests/ -x
   ```

### Adding or changing an EHRFire FHIR endpoint

EHRFire endpoints follow the standard FHIR R5 URL pattern and are registered
in `projects/ehrfire/apps/api/src/ehrfire_api/urls.py`. The views are in
`fhir.py`. All access goes through `ehrfire_core.authorization.enforcement`.

1. **Check if the resource type is in the registry.**
   `projects/ehrfire/packages/fhir-r5/src/ehrfire_fhir_r5/catalog.py`
   must list the resource type in `REPOSITORY_TYPES`.

2. **All new FHIR REST routes are disabled by default.** New resource types
   get repository support before they get REST routes. This is the M05 pattern.

3. **EHRFire has its own OpenAPI endpoint** at `/fhir/R5/openapi.json` —
   generated from `projects/ehrfire/apps/api/src/ehrfire_api/schema.py`.
   It is separate from the Pipeline contract.

## Versioning rules

- The current contract is `v1`. Breaking changes (removing fields, changing
  types) require a new version (`v2`).
- Additive changes (new optional fields, new endpoints) are allowed in `v1`.
- Do not add `required: true` to an existing response field — that is a
  breaking change.

## Standard HTTP status codes for Pipeline endpoints

| Code  | Meaning                                      |
| ----- | -------------------------------------------- |
| `202` | Async job accepted                           |
| `400` | Invalid or disabled request body             |
| `401` | Session expired or terminated                |
| `403` | Not authorized                               |
| `413` | Request body exceeds byte limit              |
| `414` | Request target exceeds byte limit            |
| `429` | Rate or capacity limit reached               |
| `503` | Required session/request control unavailable |

## Anti-patterns

| Avoid                                                 | Prefer                                             |
| ----------------------------------------------------- | -------------------------------------------------- |
| Writing the Django view before updating the contract  | Contract first, always                             |
| Committing the view without regenerating the client   | `pnpm generate:contracts` in the same commit       |
| Adding `required: true` to an existing response field | Additive only in v1                                |
| Putting a new Pipeline endpoint on `/fhir/*`          | `/api/v1/*` for Pipeline; `/fhir/R5/*` for EHRFire |
| Hand-editing `packages/api-client/src/`               | Always generate; never edit generated files        |

## Exit condition

The contract YAML is updated and validates, the TypeScript client is
regenerated, the Django view is registered and tested, and the endpoint
returns the documented response shape.
