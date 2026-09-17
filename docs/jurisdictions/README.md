# Jurisdiction-pack boundary

HiPerCare uses one country-neutral domain core and pins an exact country-pack
version on every active deployment. Pack lookup fails closed; it never falls
back from an unknown version or country.

Currently registered foundation packs:

| Key               | Display name  | Status                   |
| ----------------- | ------------- | ------------------------ |
| `us/foundation-1` | United States | Identity-only foundation |
| `bo/foundation-1` | Bolivia       | Identity-only foundation |

These entries do **not** encode or approve clinical content, consent wording,
retention, terminology, reporting, regulatory classification, or legal
interpretation. Those artifacts require accountable country reviewers and new
versioned pack content with tests. Country-specific code may narrow shared
behavior, but it cannot weaken tenant isolation, authorization, audit,
provenance, clinician review, or workflow safety invariants.
