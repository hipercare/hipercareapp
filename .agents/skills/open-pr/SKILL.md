---
name: open-pr
description: >
  Prepare a scoped Git commit or pull request with Conventional Commit formatting,
  pre-flight safety and boundary checks, and verification evidence. Use when
  asked to open or prepare a PR or commit changes.
---

# Open PR / Prepare Commit

**Use when preparing a commit, staging changes, or creating a pull request.**
Apply [minimal-change](../minimal-change/SKILL.md) to ensure the diff contains
only necessary modifications.

## Steps

1. **Inspect working tree state:**

   ```bash
   git status
   git diff --stat
   ```

   Confirm that only files relevant to the current task are modified. Untracked
   or temporary files must be cleaned or kept unstaged.

2. **Pre-flight safety and secrets audit (Crucial):**
   Verify that **none** of the following are being committed:
   - Credentials, API tokens, secret keys
   - Environment files (`env/*.env`, except `.env.example` templates)
   - Real patient data or identifiable clinical documents (must be synthetic only)
   - SQLite databases or transient test output (`*.db`, `*.sqlite3`)

3. **Run repository verification:**
   Always run boundary and lint/test checks on the affected packages:

   ```bash
   # 1. Boundary check (MANDATORY on any Python change)
   conda activate hipercare && python scripts/check-open-source-boundaries.py

   # 2. Package-specific verification
   # If EHRFire changed:
   python -m pytest projects/ehrfire/apps/api/tests/ -x
   # If Pipeline changed:
   python -m pytest services/pipeline/api/tests/ -x
   # If Frontend changed:
   pnpm --filter @hipercare/web typecheck && pnpm --filter @hipercare/web test
   ```

4. **Format the commit message (Conventional Commits):**
   Use standard conventional prefixes with an explicit scope:
   - `feat(ehrfire): ...` or `feat(pipeline): ...` or `feat(web): ...`
   - `fix(ehrfire-core): ...`
   - `docs(agents): ...`
   - `refactor(...)`, `test(...)`, `chore(...)`

   ```text
   <type>(<scope>): <short imperative description>

   - Bulleted summary of what changed
   - Any architectural or boundary considerations
   ```

5. **Draft the PR description:**
   If creating a PR or preparing a PR summary for the user, use this structure:
   ```markdown
   ## Summary of Changes

   - <high-level summary of modifications>

   ## Safety & Boundary Verification

   - [x] No credentials, real PHI, or secret-bearing env files committed
   - [x] `scripts/check-open-source-boundaries.py` passed
   - [x] Package tests passed: `<command executed>`

   ## Breaking Changes & Migrations

   - None (or list migrations/contract updates)
   ```

## Anti-patterns

| Avoid                                          | Prefer                                           |
| ---------------------------------------------- | ------------------------------------------------ |
| Committing `.env` or local secrets             | Redacted `.env.example` templates only           |
| Skipping boundary check before committing      | Run `check-open-source-boundaries.py` every time |
| Vague commit messages (`"fix stuff"`, `"wip"`) | Conventional commits: `fix(pipeline): ...`       |
| Staging unrelated files from the worktree      | Stage only files touched for this specific task  |

## Exit condition

The working tree is clean or properly staged, all pre-commit boundary and test
checks pass, commit message/PR summary is drafted with verification proof, and no
secrets or sensitive data are staged.
