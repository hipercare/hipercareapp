---
name: minimal-change
description: >
  Scope control for every implementation task. Use this skill before writing any
  code to decide exactly what to touch and what to leave alone.
---

# Minimal Change

**Use for every implementation task before writing a single line of code.**
Apply [implementation-planning](../implementation-planning/SKILL.md) when the
task requires more than one focused edit session.

## Steps

1. **Read the task boundary.** Identify the single component that owns the
   behaviour being changed. Refer to the ownership table in `AGENTS.md` and the
   [architecture skill](../architecture/SKILL.md):
   - FHIR resource storage, audit, outbox → `projects/ehrfire/packages/ehrfire-core/`
   - FHIR REST endpoints → `projects/ehrfire/apps/api/src/ehrfire_api/`
   - Product jobs, pipelines, reviews → `services/pipeline/api/src/hipercare/`
   - Frontend pages/UI → `apps/web/src/prototype/`
   - Shared API contract → `packages/contracts/openapi/hipercare-core-v1.yaml`

2. **State the edit list before touching files.** Write it in `.agents/PLAN.md`:

   ```
   Files I will change:
   - <path> — reason
   Files I will NOT change (and why I was tempted):
   - <path> — out of scope
   ```

3. **Make the smallest change that satisfies the requirement.** If you find
   something adjacent that could be "improved", note it in `.agents/PLAN.md`
   under "Follow-up" and do not touch it now.

4. **Verify the affected package only.** Run only the tests that cover what
   you changed — not the full suite:

   ```bash
   # EHRFire core/API change
   conda activate hipercare && python -m pytest projects/ehrfire/apps/api/tests/ -x

   # Pipeline change
   conda activate hipercare && python -m pytest services/pipeline/api/tests/ -x

   # Frontend change
   pnpm --filter @hipercare/web typecheck && pnpm --filter @hipercare/web test

   # Boundary check (always run after any Python edit)
   conda activate hipercare && python scripts/check-open-source-boundaries.py
   ```

5. **Stop.** Do not open follow-up work in the same session unless the user
   explicitly asks.

## Anti-patterns

| Avoid                                                 | Prefer                                                     |
| ----------------------------------------------------- | ---------------------------------------------------------- |
| Touching Pipeline files while fixing an EHRFire bug   | Fix only in EHRFire; note Pipeline implications in PLAN.md |
| Reformatting unrelated code in the same PR            | Separate formatting-only commit or skip entirely           |
| Adding a helper "while you're in there"               | Log it as a follow-up                                      |
| Importing from `services/` inside `projects/ehrfire/` | Never — this is a hard boundary (see AGENTS.md)            |
| Running the full test suite for a one-file change     | Run only the affected package's tests                      |

## Exit condition

The change is exactly as large as the stated requirement, all affected package
tests pass, and the boundary check passes. No other files were modified.
