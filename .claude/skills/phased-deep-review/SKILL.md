---
name: phased-deep-review
version: 1.0.0
description: |
  Two-stage AI code review workflow for large, high-stakes PRs. Stage 1 produces structured findings through phased, human-gated exploration. Stage 2 filters findings and posts calibrated GitHub PR comments.
  Use when reviewing PRs that (a) span multiple layers (frontend, backend, infra), (b) have 20+ changed files, or (c) carry high blast radius (auth, deployment, financial logic). For smaller diffs, prefer `/review` instead — this workflow's overhead is wasted on <10-file single-layer changes.
  Trigger phrases: "phased review", "deep review", "stage-1 review", "review this big PR".
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - Write
  - Edit
  - Agent
  - TaskCreate
  - TaskUpdate
  - TaskList
  - TaskGet
  - WebFetch
---

# Phased Deep Review

A human-gated, multi-phase code review workflow. Produces persistent on-disk findings (`AI_REVIEW/`) that survive context compaction, and optionally drafts filtered GitHub PR comments (`AI_GITHUB_COMMENTS/`).

## Entry rules (override anything below)

1. **Never read code before the human sets priorities.** Run the scope commands in §1 of `RUNBOOK.md`, propose phases, then stop. **Exception:** when auto mode is invoked (§0 of `RUNBOOK.md`), the model self-prioritizes, writes the phase plan to disk, and proceeds without pausing.
2. **Never start a new phase without reporting the previous one.** Human may redirect. **Exception in auto mode:** report the previous phase, then continue immediately to the next.
3. **Never post to GitHub without explicit approval.** Draft → wait. **This gate is NOT bypassed by auto mode** — posting is hard to reverse and externally visible.
4. **Write to disk after every phase.** Snapshots are the recovery point.
5. **A blocker does not end the review.** Complete every agreed phase — MEDIUM/LOW findings live in adjacent files that an early stop misses.

## Execution

The full procedure is in **`RUNBOOK.md`** (this directory). Follow it step by step. Do not improvise the order.

Supporting files (all in this directory — read on demand, not upfront):

| File | When to read |
|------|--------------|
| `RUNBOOK.md` | **Start here.** Step-by-step execution. |
| `ABOUT.md` | Context on when/why to use this workflow vs. a single-pass review. |
| `directory-template.md` | Step 3 — creating `AI_REVIEW/` structure. |
| `severity-taxonomy.md` | Step 4d — assigning Critical/High/Medium/Low. |
| `snapshot-template.md` | Step 4e — writing per-phase snapshots. |
| `questions-template.md` | Step 3 init + step 4d — open-questions ledger. |
| `filtering-rules.md` | Step 6b — Stage 2 only, when filtering for GitHub comments. |
| `sensitivity-rules.md` | Step 6d — Stage 2 only, scrubbing external comments. |

## Invocation

Usually triggered by `/phased-review` (slash command) or by the user saying "do a phased deep review on this PR." When invoked:

1. Read `RUNBOOK.md` end-to-end before doing anything else.
2. Execute step 1 (Orient) and stop — wait for the human's priority list.
3. Continue phase by phase, gating on human acknowledgment between phases per step 4f.

### Auto mode

When the user passes `auto` (e.g. `/phased-review auto`, `/phased-review --auto`, or "phased review, auto mode" in prose), the per-phase gates are removed and the model runs Stage 1 end-to-end. See `RUNBOOK.md` §0 for the full procedure. The GitHub-post gate (step 6e) still applies.

## Outputs

- **Stage 1:** `AI_REVIEW/` in the target repo — snapshots, findings, issues, strengths, questions ledger, summary.
- **Stage 2 (optional):** `AI_GITHUB_COMMENTS/PLAN.md` — drafted review body + inline comments, ready for human approval before posting.
- **Stage 3 (optional):** `AI_GITHUB_COMMENTS_{N}/` — per-round response artifacts when the author replies.
