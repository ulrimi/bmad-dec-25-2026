# Directory Template

Copy this structure into a ticket directory to run this workflow.

---

## Stage 1 — Review

```
AI_REVIEW/
├── ISSUES.md                        # Index table: one line per issue, all severities, links to detail
├── meta/
│   └── review-process.md            # process doc + phase table agreed with human
├── findings/
│   ├── security.md                  # one per domain — full analytical record
│   ├── infrastructure.md
│   ├── frontend-dag.md              # name matches the feature area
│   ├── code-quality.md
│   └── test-coverage.md
├── issues/
│   ├── CRITICAL-A.1-short-name.md   # standalone files for CRITICAL and HIGH only — internal phase-prefixed IDs
│   ├── HIGH-B.2-short-name.md
│   └── .gitkeep
├── questions/
│   └── open-questions.md            # ledger — single source of truth for human-facing questions
├── strengths/
│   ├── dag-architecture-strengths.md
│   └── .gitkeep
└── notes/
    ├── phase-A-auth-security-snapshot.md
    ├── phase-B-infrastructure-snapshot.md
    ├── phase-C-dag-editor-snapshot.md
    └── .gitkeep
```

### Naming conventions

- **ISSUES.md** — Root-level index. One-line-per-issue table across all severities. Links to standalone file (HIGH/CRITICAL) or findings file (MEDIUM/LOW). The "what broke" view.
- **findings/** — `{domain}.md`. One file per review domain. The full analytical record: positives, observations, open questions (referenced by ID — see `questions/`), and all issues (all severities) with context. MEDIUM and LOW issues live here only.
- **issues/** — `{INTERNAL-ID}-{short-description}.md` (e.g., `HIGH-A.1-downgrade-roundtrip.md`). Internal IDs use full severity words + phase letter: `{HIGH|MEDIUM|LOW|CRITICAL}-{Phase}.{N}`. Standalone actionable docs for Critical and High findings only. Each is self-contained — a different engineer could pick it up cold. External renumbering (`HIGH-1`, `CRITICAL-1`) happens only at `PLAN.md` draft time — see `RUNBOOK.md` step 6c.
- **questions/open-questions.md** — Single ledger file for human-facing questions across all phases. Append-only; status-tracked (`OPEN` / `RESOLVED` / `DEFERRED`). IDs use `Q-{Phase}.{N}` (e.g., `Q-A.1`). When a later phase's findings answer an earlier question, mark `RESOLVED` with a one-line resolution rather than deleting. This is the canonical source for the Stage 2 question set; do not duplicate the canonical state into snapshots or findings files — reference by ID instead.
- **strengths/** — `{area}-strengths.md`. Patterns worth replicating.
- **notes/** — `phase-{letter}-{area}-snapshot.md`. Written after each phase completes. Recovery point for context loss.

---

## Stage 2 — GitHub Comments

```
AI_GITHUB_COMMENTS/
├── plan/
│   ├── PLAN.md                      # full review draft — human approves before posting
│   ├── candidate-comments/          # optional: drafts before filtering
│   │   └── .gitkeep
│   └── user-guidance/               # human-provided rules
│       ├── comment-filtering-rules.md
│       └── aws-account-ids.md       # sensitivity rules (account IDs, URLs, etc.)
└── output/
    ├── review-posted.md             # confirmation + URL after posting
    └── .gitkeep
```

`PLAN.md` ends with an `## Internal cross-reference (not posted)` table mapping each external ID (`HIGH-1`, `MEDIUM-1`, ...) to the internal phase-prefixed ID (`HIGH-A.1`, `MEDIUM-B.3`) and `file:line`. The human reviewer uses this to trace any GitHub thread back to `findings/` or the ledger; the table never posts. See `RUNBOOK.md` step 6c for the translation rule.

---

## Phase Execution Table (template)

Fill this in with the human during priority alignment:

| Phase | Area | Rationale |
|-------|------|-----------|
| ? | ? | Human top concern |
| ? | ? | ? |
| ? | ? | ? |
| ? | ? | ? |
| ? | ? | ? |

Order by human-stated risk priority, not by code layer.
