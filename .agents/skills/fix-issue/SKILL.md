---
name: fix-issue
description: >
  Structured approach to bug fixes. Use when something is broken, a test is
  failing, or a user reports unexpected behaviour.
---

# Fix Issue

**Use when asked to fix a bug, a failing test, or unexpected behaviour.**
Apply [minimal-change](../minimal-change/SKILL.md) — fix only the root cause,
nothing else.

## Steps

1. **Reproduce the failure first.** Run the failing test or replicate the
   symptom before touching any code:

   ```bash
   conda activate hipercare

   # Run a specific failing test
   python -m pytest projects/ehrfire/apps/api/tests/test_fhir_api.py::test_name -x -s

   # Or for frontend
   pnpm --filter @hipercare/web test
   ```

   If you cannot reproduce it, say so. Do not fix what you cannot observe.

2. **Find the root cause.** Read the traceback from bottom to top. Identify:
   - Which package owns the broken code (see [architecture](../architecture/SKILL.md))
   - Whether it is a logic bug, a missing constraint, a wrong import, or a
     misconfiguration
   - Whether the bug is in `projects/ehrfire/` (open-source) or `services/`
     (private) — this determines who can touch it

3. **Write the root cause in `.agents/PLAN.md`** before changing anything:

   ```
   Root cause: <one sentence>
   File: <path>
   Line(s): <range>
   Fix: <what will change>
   Not touching: <what I was tempted to change but won't>
   ```

4. **Make the fix.** Apply [minimal-change](../minimal-change/SKILL.md). One
   logical change. Do not refactor around the fix.

5. **Add a regression test** that would have caught this bug. Place it in the
   correct test file for the affected package
   (see [testing-standards](../testing-standards/SKILL.md)).

6. **Verify the fix.**
   ```bash
   # Reproduce scenario passes now
   python -m pytest <failing test path> -x

   # Full package suite still passes
   python -m pytest <package tests dir> -x

   # Boundary check still passes
   python scripts/check-open-source-boundaries.py
   ```

## Common failure patterns in this repo

| Symptom                                                               | Likely cause                                      | Where to look                             |
| --------------------------------------------------------------------- | ------------------------------------------------- | ----------------------------------------- |
| `AccessDenied` unexpectedly                                           | Authorization scope not set in test               | `synthetic_backend.py` fixture            |
| `TypeError: FHIR resource versions are append-only`                   | Code calling `.update()` on `FhirResourceVersion` | Use `repository.py`, never direct ORM     |
| `ImproperlyConfigured: Private EHRFire requires EHRFIRE_DATABASE_URL` | Running `services/ehrfire` without env var        | Check test settings                       |
| Import error mixing `hipercare.*` into `ehrfire_*`                    | Boundary violation                                | `scripts/check-open-source-boundaries.py` |
| Frontend TypeScript error on API types                                | Generated client out of date                      | `pnpm generate:contracts`                 |
| `poetry env info` shows wrong prefix                                  | Conda env not active                              | `conda activate hipercare`                |

## Anti-patterns

| Avoid                                             | Prefer                                  |
| ------------------------------------------------- | --------------------------------------- |
| Fixing the symptom without finding the root cause | Trace the error to its source           |
| Changing unrelated code "while fixing"            | One logical fix per session             |
| Skipping the regression test                      | Always add one                          |
| Assuming the remote repo is the same as local     | Read local worktree; `git status` first |

## Exit condition

The original failure is gone, a regression test covers it, the full package
suite passes, and the boundary check passes. Root cause is documented in
`.agents/PLAN.md`.
