---
name: phased-review
description: Perform the user's human-gated, multi-phase deep review for large or high-stakes pull requests. Use when they invoke `$phased-review`, ask for a phased/deep/stage-1 review, or need a persistent review record across a large multi-layer change; use `auto` or `--auto` to remove phase gates but never the GitHub-post approval gate.
---

# Phased Review

This is the Codex invocation for the existing Claude workflow. Its canonical runbook and templates live at `~/.local/share/bmad/phased-deep-review/`, so improvements to that workflow stay available in both applications.

## Required procedure

1. Read `~/.local/share/bmad/phased-deep-review/RUNBOOK.md` end-to-end before inspecting code.
2. Also read the support files named by the runbook as their steps require; resolve paths relative to that skill directory.
3. Follow the runbook’s ordering, outputs, severity taxonomy, and on-disk recovery artifacts exactly.
4. In normal mode, orient, propose phases, write the review structure, and stop for the user's priorities before reading implementation code. Report after every completed phase and wait for acknowledgment before beginning the next.
5. In `auto`/`--auto` mode, self-prioritize and proceed through Stage 1 while still writing the phase plan and phase snapshots. Report each phase before continuing.
6. Never post GitHub comments or submit a review without explicit user approval. Draft the comments and wait even in auto mode.

## Invocation

Use `$phased-review [target]` for the gated workflow, or `$phased-review auto [target]` for Stage 1 without per-phase pauses. Persist artifacts in the target repository exactly as the runbook prescribes (`AI_REVIEW/`, then optional `AI_GITHUB_COMMENTS/`).
