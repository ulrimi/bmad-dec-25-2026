# Phase 8: Self-Review (MANDATORY — Lightweight, Inline)

**Purpose**: Catch obvious correctness/security/scope errors on this story's own diff before committing. **Inline only — no subagents, no `/review` fan-out.** Maximum-rigor multi-agent review is reserved for a deliberate, amortized end-of-epic pass (`/max-review`), not paid per story.

> **CRITICAL**: This phase runs on EVERY story but is intentionally cheap.
> - Do **NOT** spawn review subagents.
> - Do **NOT** invoke `/max-review` here (that is the epic-end / on-demand deep review — see Phase 11).
> - Do the review yourself, in this context, against the checklist below.

Also run any project-required reviews, including `workflows/privacy-review.md` when specified. Record outcomes before completion.

```yaml
8.1 Inline Self-Review of the Uncommitted Diff:
    Get the story's changes and review them yourself — no agents:

    # git diff HEAD   (and --staged if anything is staged)

    Read each changed hunk and the function it lives in. Every finding must cite file:line.
    Evaluate against the checklist (blocking gate-IDs from CLAUDE.md noted):

    - Correctness            — logic errors, off-by-one, wrong conditionals, unhandled returns, broken edges
    - Security (obvious)     — injection, hardcoded secrets, missing validation on external input
    - Error handling (EH-01) — swallowed exceptions, missing/unreachable failure paths
    - Scope (MB-01)          — changes beyond the story's acceptance criteria; feature creep
    - Tests (TQ-01)          — new logic without coverage; assertions that cannot fail
    - Docs/consistency (DOC-01) — public API changed without doc update; CLAUDE.md style
    - Circular deps (MB-03)  — new import cycles introduced
    - Dead code              — unused imports/vars, leftover debug, commented-out blocks

8.2 Triage Findings:
    | Severity | Action |
    |----------|--------|
    | Critical (bugs, security) | Fix immediately |
    | High (correctness, perf)  | Fix immediately |
    | Medium (consistency, improvements) | Fix |
    | Nit (style, naming, minor) | Skip — log, do not fix (avoids churn / diff noise) |

8.3 Apply Fixes Inline:
    For each Critical/High/Medium finding: Read the file, apply the fix (Edit).
    If a fix is ambiguous, use best judgment aligned with CLAUDE.md style.

    Escalate (do NOT silently resolve) when a fix needs design judgment:
    - Architectural boundary violation
    - Security-critical finding with unclear remediation
      "⚠️ Escalation: [description]. [C]ontinue with best guess, [A]sk, [S]kip this finding"

8.4 Re-Validate (only if fixes were applied):
    If 8.3 changed any file, re-run tests + lint.
    Apply the Phase 5.1 caveats: TIMEOUT CAVEAT (accept a pass even if the summary line is cut off)
    and LARGE OUTPUT CAVEAT (do not paste >200 lines of output into context).
    If a fix broke something: adjust until green.
    If NO fixes were applied: skip re-validation — nothing has changed since Phase 5/6.

8.5 Log Review Outcome (for Phase 9 completion notes):
    ### Self-Review Results
    - Findings: [N] total ([X] critical/high, [Y] medium, [Z] nits)
    - Fixed: [N] (medium+)
    - Skipped: [N] nits
    - Deep review: deferred to /max-review (run at epic end via Phase 11, or on demand)
```

**Where the heavier checks live** (so nothing is lost by keeping this phase cheap):
- **Runtime / behavioral verification** (run the app with the feature enabled) — Phase 6.75, opt-in via `core-config.yaml`.
- **Maximum-rigor multi-agent review** (9 specialists, red team, per-finding chain-of-verification) — `/max-review`, run deliberately. Phase 11 offers it on the cumulative branch diff once all stories are complete.

## Next Phase

Read `~/.claude/commands/implement/phase-9-completion.md` to proceed.
