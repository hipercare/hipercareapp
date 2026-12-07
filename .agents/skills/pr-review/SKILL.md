---
name: pr-review
description: >
  Structured checklist for reviewing a diff or pull request. Use when asked to
  "review this PR", "check this diff", or "look at these changes".
---

# PR Review

**Use when asked to review a pull request or a set of changes.**
Write review output to `.agents/REVIEW.md`.

## Steps

1. **Read the diff.** Use `git diff main` or the supplied diff. Do not make
   assumptions about what changed — read it.

2. **Check boundary violations first** (the most critical issue in this repo):

   ```bash
   conda activate hipercare && python scripts/check-open-source-boundaries.py
   ```

   Flag immediately if any `projects/ehrfire/` file imports from `services/` or
   `extensions/hipercare_access_policies/`. This is a hard rule — see `AGENTS.md`.

3. **Work through this checklist:**

   ### Correctness
   - [ ] Does the change do what the PR description says?
   - [ ] Are Django model changes append-only where required?
         (Resource versions, audit events, outbox events must never be mutated)
   - [ ] If a FHIR endpoint was added/changed, does it go through authorization
         enforcement? (`ehrfire_core.authorization.enforcement`)
   - [ ] If Pipeline was changed, does it access EHRFire only via REST (never ORM)?

   ### Scope
   - [ ] Does the diff touch only the package that owns the behaviour?
   - [ ] Are there unrelated reformats or refactors bundled in?
   - [ ] Any speculative "while we're here" additions?

   ### Tests
   - [ ] Is new behaviour covered by at least one test?
   - [ ] Do the new tests use synthetic data only? No real PHI, no hardcoded
         production values.
   - [ ] Does the test use the right runner for its package?
         (see [testing-standards](../testing-standards/SKILL.md))

   ### Clinical safety flags (escalate immediately if any apply)
   - [ ] Does any change enable a clinical workflow, model call, or chart mutation
         that is not in the approved scope?
   - [ ] Does any change weaken CSRF, session, or access control?
   - [ ] Does any change add credentials, real patient data, or PHI?

   ### Schema and contract
   - [ ] If a Django model changed, is there a migration?
   - [ ] If an API endpoint changed, is `packages/contracts/openapi/hipercare-core-v1.yaml`
         updated? Was the generated client regenerated?
         (`pnpm generate:contracts`)

4. **Write findings to `.agents/REVIEW.md`** using this format:

   ```markdown
   ## Review: <PR title or description>

   ### Must fix

   - <blocking issue>

   ### Should fix

   - <non-blocking but important>

   ### Notes

   - <observations, not action items>

   ### Verdict

   APPROVE / REQUEST CHANGES / NEEDS DISCUSSION
   ```

5. **Present the review.** Do not make edits yourself unless the user asks.

## Anti-patterns

| Avoid                                          | Prefer                             |
| ---------------------------------------------- | ---------------------------------- |
| Reviewing only the lines that look interesting | Work the full checklist            |
| Flagging style issues as blockers              | Style issues go in "Notes"         |
| Fixing the code during review                  | Write findings; let the author fix |
| Skipping the boundary check                    | Always run it first                |

## Exit condition

`.agents/REVIEW.md` is populated with findings and a verdict. The review is
presented to the user. No code was changed by the reviewer.
