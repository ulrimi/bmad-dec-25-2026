---
allowed-tools: Bash, Read, Glob, Grep, Write, Edit, Agent, TaskCreate, TaskUpdate, TaskList, TaskGet, WebFetch
argument-hint: "[git-range | PR# | branch]  — defaults to main...HEAD"
description: Phased deep review — 2-stage human-gated workflow for large/high-stakes PRs. Produces persistent AI_REVIEW/ findings, optionally drafts filtered GitHub comments. Use for 20+ file or cross-layer PRs; for smaller diffs, use /review instead.
---

# Phased Deep Review

Invoke the `phased-deep-review` skill on the current repo.

**Target:** `$ARGUMENTS` (git range, PR number, or branch name; defaults to `main...HEAD` if empty)
**Output:** `./AI_REVIEW/` in the current working directory (Stage 1), `./AI_GITHUB_COMMENTS/` if Stage 2 is requested.

## Standing review directives (override the orient gate)

Do **not** stop after proposing phases to ask the operator what to focus on. These are the standing answers — apply them automatically every time:

1. **All phases equally important.** Do not risk-rank or reorder. Cover every proposed phase with equal rigor. (This overrides auto mode §0's risk-heuristic self-prioritization — no financial/auth-first ordering.)
2. **One subagent per phase, run in parallel.** After finalizing the phase breakdown, deploy one `Agent` per phase in a single message so they run concurrently. Each subagent reviews **read-only** and writes its phase snapshot + findings to `AI_REVIEW/` per the RUNBOOK. No subagent edits code.
3. **Fix MEDIUM and above automatically — serially, after review completes.** Once all phase subagents return, collect findings, then run a single serial fix pass that applies edits for every MEDIUM / HIGH / CRITICAL finding. Serial (not parallel) so concurrent writes can't collide. Re-run any relevant build/test/lint after fixing.
4. **Nits (LOW) at agent discretion.** Fix trivially-safe LOWs in the same serial pass when obviously correct; otherwise leave them as findings. Don't ask.

## Steps

1. Load `~/.claude/skills/phased-deep-review/SKILL.md` and `~/.claude/skills/phased-deep-review/RUNBOOK.md`. Read both fully before starting.
2. Run RUNBOOK §1 (Orient) + §2 (Agree on Phases) to determine the phase breakdown, then **apply the Standing Directives above instead of stopping for operator priorities.** Write the phase plan to `AI_REVIEW/meta/review-process.md` noting "equal priority, parallel per-phase subagents, auto-fix MEDIUM+, nits at discretion."
3. Create the directory structure (RUNBOOK §3), then **deploy one read-only review subagent per phase in parallel** (single message, multiple `Agent` calls). Each follows §4 (Predict → Read → Trace → File Findings → Snapshot) for its phase and writes everything to disk.
4. When all subagents return, do the §5 summarize pass (triage ledger, `ISSUES.md`, `summary.md`, `relationships.md`).
5. **Serial fix pass:** apply edits for every MEDIUM/HIGH/CRITICAL finding and any clear-cut LOWs, one at a time. After fixing, re-run build/test/lint and record what changed in `AI_REVIEW/` (note resolution + `file:line` on each finding).
6. Stage 2 (GitHub comments) and Stage 3 (response rounds) only if the human explicitly asks.

## Reminders that override anything else

- The standing directives replace the priority gate **only**. Every other RUNBOOK rule still holds.
- Review subagents are read-only; **all code edits happen in the single serial fix pass after review**, never inside a parallel subagent.
- Never post to GitHub without explicit approval — draft `PLAN.md`, then wait. (Auto-fixing the working tree is allowed; posting externally is not.)
- A CRITICAL/HIGH blocker does **not** end the review. Complete every phase, then fix.
- Write snapshots to disk after every phase; they are the recovery point if context compacts.
