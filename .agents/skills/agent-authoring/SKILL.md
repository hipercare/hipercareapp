---
name: agent-authoring
description: >
  Create or maintain portable Agent Skills in .agents/skills, with narrow
  triggers, minimal duplication, and safe tool permissions. Use for skill
  authoring.
---

# Agent Authoring

**Use when adding, updating, or auditing skills in `.agents/skills/**/SKILL.md`.**
Root `AGENTS.md` holds universally applicable rules; skills provide concrete,
task-specific procedures and verification commands.

## What a good skill contains

1. **Discoverable frontmatter:**
   - `name`: lowercase-hyphenated, matching the directory name exactly.
   - `description`: 1–2 sentences explaining _what_ it does and ending with a
     clear trigger: `"Use for <X>"` or `"Use when <Y>"`.

2. **Context & Ownership:**
   - References real paths, real package names, and real commands from this repo.
   - Respects the two-backend rule (`projects/ehrfire` vs `services/pipeline`).

3. **Concrete Workflow:**
   - Ordered step-by-step procedure (typically 3–6 steps).
   - Concrete examples of right vs. wrong choices (anti-patterns table).
   - Clear verification commands (e.g., specific test runner, boundary script).

4. **Exit condition:**
   - One concise sentence describing exactly what "done" looks like so the agent
     stops.

## Authoring procedure

1. **Verify need:** Check whether an existing skill can handle the task or if
   the topic is short enough (<5 lines) to belong directly in `AGENTS.md`.
   Only create a skill for repeated, multi-step task types.
2. **Inspect repo facts:** Inspect actual code, tests, and configuration rather
   than guessing commands or directory layouts.
3. **Draft the skill:** Create `.agents/skills/<name>/SKILL.md` following the
   standard structure.
4. **Update table in `AGENTS.md`:** Add the new skill to the `Agent Skills`
   table at the top of `AGENTS.md`.
5. **Safety check:** Ensure the skill never instructs agents to bypass sandbox
   rules, commit credentials, weaken clinical authorization, or run destructive
   commands (`down -v`, `git reset --hard`).

## Anti-patterns

| Avoid                                             | Prefer                                         |
| ------------------------------------------------- | ---------------------------------------------- |
| Creating skills for single files or one-off tasks | Skills for repeated task types                 |
| Copying broad rules from `AGENTS.md`              | Link to `AGENTS.md` instead                    |
| Generic advice ("write good code")                | Specific commands, paths, and patterns         |
| Inventing test runners or scripts                 | Use real repo commands (e.g. `pytest`, `pnpm`) |

## Exit condition

The skill is created at `.agents/skills/<name>/SKILL.md` with valid YAML
frontmatter, referenced in `AGENTS.md`, and all relative path links resolve.
