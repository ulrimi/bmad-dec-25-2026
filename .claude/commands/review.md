---
allowed-tools: Bash(git diff:*), Bash(git status:*), Bash(git log:*), Bash(git show:*), Read, Glob, Grep, Edit
argument-hint: "[git-range | path/to/file]   (default: uncommitted changes)"
description: Lightweight inline code review — catches obvious correctness/security/scope issues on a diff. No subagents, no fan-out. For maximum-rigor multi-agent review (9 specialists, red team, chain-of-verification) use /max-review.
---

# Code Review — Lightweight (Inline)

A fast, single-pass review of a diff. **No subagents, no token fan-out.** This is the everyday, budget-conscious review.

> For maximum rigor (9 parallel specialists, per-finding chain-of-verification, red team, synthesis judge) use **`/max-review`** instead — invoke it deliberately, e.g. once at the end of an epic. This command intentionally trades that depth for near-zero cost.

---

## Step 1: Acquire the diff

```bash
# Default: uncommitted changes. Or use the passed git range / path.
git diff HEAD 2>/dev/null
git diff --staged 2>/dev/null   # also include staged
git diff --stat HEAD
```

If an argument is a git range (e.g. `origin/main..HEAD`) review that range; if a path, review that file's current content.

Skip rule: if all changed files are docs-only (`*.md`/`*.txt`) with no schema/config/migration touched, output `No code review needed — documentation-only changes.` and stop.

## Step 2: Review against the checklist

Read the diff and the affected functions in full. Check each finding has a precise `file:line`. Evaluate:

| Lens | Look for |
|------|----------|
| **Correctness** | logic errors, off-by-one, wrong conditionals, unhandled return values, broken edge cases |
| **Security** (obvious) | injection, hardcoded secrets, missing validation on external input, unsafe deserialization |
| **Error handling** (EH-01) | swallowed exceptions, missing failure paths, error states that can't be reached |
| **Scope** (MB-01) | changes beyond the stated goal; feature creep; unrequested configurability |
| **Tests** (TQ-01) | new logic without coverage; assertions that can't fail |
| **Docs/consistency** (DOC-01) | public API changed without doc update; deviation from CLAUDE.md style |
| **Dead code** | unused imports/vars, leftover debug, commented-out blocks |

## Step 3: Report

```markdown
## Review — [N] findings

| # | Severity | file:line | Issue | Suggested fix |
|---|----------|-----------|-------|---------------|
| 1 | High     | svc.py:45 | Unvalidated user input reaches query | Parameterize / validate |

(If 0: "✅ No issues found.")
```

Severity = Critical / High / Medium / Nit. Nits are informational — list, don't churn.

## Step 4 (optional): Apply fixes

If invoked with `--fix` (or the user asks), apply Critical/High/Medium fixes inline (Read → Edit), skip Nits, then re-run lint/tests if any fix was applied. Otherwise stop after the report.
