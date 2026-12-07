---
name: implementation-planning
description: >
  Structured planning for feature work. Use when asked to "plan", "design", or
  "help build" something that spans more than one file or package.
---

# Implementation Planning

**Use when asked to plan a feature, design an addition, or scope out work
that touches more than one package.** Apply
[minimal-change](../minimal-change/SKILL.md) once the plan is approved and
execution begins.

## Steps

1. **Read the current state.** Before proposing anything:
   - Check `docs/implementation-status.md` for the current milestone inventory
   - Check `PLAN.md` for the stated delivery scope
   - Check `AGENTS.md` for the non-negotiable constraints that apply
   - Inspect the relevant source paths in the worktree (`git status` first)

2. **State what already exists.** Many things are partially built. Never plan
   to create something that is already there. Example:
   - API contract skeleton: `packages/contracts/openapi/hipercare-core-v1.yaml`
   - Generated client: `packages/api-client/`
   - Prototype screens: `apps/web/src/prototype/`
   - Synthetic fixture data: `apps/web/src/prototype/data.ts`

3. **Write the plan to `.agents/PLAN.md`** using this structure:

   ```markdown
   ## Goal

   <One sentence: what behaviour will exist that doesn't now>

   ## Milestone breakdown

   Each milestone must be independently testable and deliverable in ≤ 1 week.

   ### M1 — <name>

   - Touches: <files/packages>
   - Acceptance: <concrete check that proves it works>
   - Deferred: <what is explicitly NOT in this milestone>

   ### M2 — ...

   ## Deferred (not in scope)

   <Explicit list of things that could be done but aren't — prevents scope creep>

   ## Risks / open questions

   <Things that need a decision before coding starts>
   ```

4. **Present the plan and wait for approval.** Do not start writing code until
   the user confirms the milestone breakdown. For complex plans, use
   `/plan` in the UI to trigger the interactive planning mode.

5. **On approval**, execute milestone-by-milestone using
   [minimal-change](../minimal-change/SKILL.md). Update `.agents/PLAN.md` as
   milestones complete.

## Conventions for this repo

- **Milestone IDs** match the existing scheme: `M01`–`M10` are taken.
  New work uses descriptive milestone names or extends existing ones.
- **Synthetic data only.** No plan may propose real patient data, real model
  calls, or production deployment steps — these are gated decisions in
  `docs/clinical-safety/open-decisions.md`.
- **Backend-only for EHRFire.** No plan may add frontend assets to
  `projects/ehrfire/` packages.
- **Contract-first for API work.** Any plan that adds endpoints must start
  with updating `packages/contracts/openapi/hipercare-core-v1.yaml` before
  any Django view is written. See [api-contract](../api-contract/SKILL.md).

## Anti-patterns

| Avoid                                                           | Prefer                                  |
| --------------------------------------------------------------- | --------------------------------------- |
| Writing code before the plan is approved                        | Plan → confirm → execute                |
| Plans that mix EHRFire and Pipeline changes in one milestone    | Separate milestones per backend         |
| "Improve X while we're at it" additions                         | Explicit deferred list                  |
| Claiming a milestone is done without a passing acceptance check | Tests must pass before milestone closes |

## Exit condition

A written, approved plan in `.agents/PLAN.md` with ≥ 1 milestone that has a
concrete acceptance criterion. The agent stops and waits for the user to say
"go ahead" before writing any code.
