# Open Questions Ledger Template

Copy this template into `AI_REVIEW/questions/open-questions.md` at the start of every review (Step 3 of `RUNBOOK.md`).

**Why a ledger:** by the time the review reaches the summary or Stage 2, the conversation context has compressed and "open questions" listed inline in 8+ snapshot/findings files are easy to lose. The ledger is one file, append-only, with status tracking. It is the only source of truth for what the human still needs to answer.

---

## ID convention

`Q-{Phase}.{N}` — phase letter, dot, sequential integer per phase.

Examples: `Q-A.1`, `Q-A.2`, `Q-B.1`, `Q-D.3`. Never reuse an ID; if a question is withdrawn, mark it `DEFERRED` and leave the row in place.

## Status values

| Status | Meaning |
|--------|---------|
| `OPEN` | Awaiting answer. Default at creation. |
| `RESOLVED` | Answered, either by the human or by a later phase reading more code. Resolution column carries a one-line how. |
| `DEFERRED` | No longer relevant (e.g., the code path changed before review finished, or scope cut). Resolution column carries why. |

Do not delete rows when status changes. The ledger is an audit trail.

## When to add a row

Immediately when the question is raised — at step 4d for the phase that raised it. Don't batch-add at end of phase: you'll forget half of them.

## When to update a row

- Any time you read code that answers an earlier question, mark it `RESOLVED` and write the one-line how.
- At Step 5a (final triage), re-read every `OPEN` row and decide: still genuinely awaiting human input? `OPEN`. Answerable now from the full review? `RESOLVED`. Irrelevant? `DEFERRED`.

---

## Template (copy this into `open-questions.md`)

```markdown
# Open Questions — {Ticket ID / PR title}

**Review:** {ticket}
**Started:** {YYYY-MM-DD}
**Maintainer:** AI reviewer (append-only ledger)

This file is the single source of truth for human-facing questions across all phases. Snapshots and findings files reference rows by ID; they do not duplicate the question text.

## Status legend

- `OPEN` — awaiting human answer
- `RESOLVED` — answered (by human, or by a later phase). Resolution column carries the one-line how.
- `DEFERRED` — no longer relevant. Resolution column carries why.

## Ledger

| ID | Phase | Status | Question | Why it matters | Resolution |
|----|-------|--------|----------|----------------|------------|
| Q-A.1 | A | OPEN | {one-sentence question} | {one-sentence stake} | — |
| Q-A.2 | A | RESOLVED | {question} | {stake} | Phase B confirmed via `path/to/file.py:NN` |
| Q-B.1 | B | OPEN | {question} | {stake} | — |

## Stage 2 hand-off

At Step 5a, every row still `OPEN` is the question set the GitHub review will fold into the review body or inline comments. Anchor inline if the question is local to a `file:line`; otherwise put it in the review body under "Questions for the author."
```

---

## Notes for the runner

- **One file.** Don't fan out to per-phase ledger files. The point is one read at summary time.
- **Append, never rewrite.** Editing earlier rows in place loses history; status updates go in the Status and Resolution columns only.
- **Reference, don't duplicate.** Other docs (snapshots, findings) reference questions by ID. The text and status only live in this ledger.
- **Width discipline.** Keep "Question" and "Why it matters" to one sentence each. Long questions belong in a `findings/` open-questions section that the ledger row links to.
- **Resolution is mandatory** when status is not `OPEN`. A row marked `RESOLVED` with no resolution string is worse than `OPEN` — the next reader has no idea what answered it.
- **Question IDs are internal only.** They live in the ledger, the snapshots, and the findings files. Externally (GitHub), questions fold into inline threads or the review body without a `Q-N` tag — the answer goes back into the thread, no ID needed. (Issue IDs follow the same internal-vs-external split — see `RUNBOOK.md` step 6c.)
