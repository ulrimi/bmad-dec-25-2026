# Phase Snapshot Template

Copy this structure when writing a snapshot after completing a phase.

---

```markdown
# Phase {LETTER} Snapshot — {Area Name}

**Date:** {YYYY-MM-DD}
**Files examined:** {count} files across {description}

---

## Files Read

| File | Purpose |
|------|---------|
| `path/to/file.ts` | One-line purpose |
| ... | ... |

---

## Architecture/Flow Trace

(Draw the end-to-end flow for this area. Use ASCII diagrams or indented trees.)

```
Component A
  └── calls B
      └── which reads from C
          └── which is configured by D
```

**Key data flow:**
- ...

---

## Strengths Found

1. **Name** — what it does and why it matters
2. ...

---

## Issues Found

Internal IDs use full severity words + phase letter: `{HIGH|MEDIUM|LOW|CRITICAL}-{Phase}.{N}`. Examples below assume the snapshot is for Phase A; replace `A` with the current phase.

### HIGH — functional correctness

**HIGH-{X}.{n}: {title}** — File: `path:line`
{description of what's wrong, how to reproduce, what impact it has}

### MEDIUM — UX / data integrity

**MEDIUM-{X}.{n}: {title}** — File: `path:line`
...

### LOW — code quality

**LOW-{X}.{n}: {title}** — File: `path:line`
...

---

## Coverage Gaps (flags for later phases)

- {thing} — no spec file; {what's untested}
- ...

---

## Open Questions

Reference the canonical ledger at `questions/open-questions.md`. List the IDs raised this phase (and any earlier IDs this phase resolved), not the full question text — the ledger has the text and status:

- Raised this phase: `Q-{X}.1`, `Q-{X}.2`, ...
- Resolved this phase: `Q-{prior}.M` — one-line how (e.g., "answered by reading `orm.py:128`").

If you find yourself copy-pasting the question text from the ledger into the snapshot, you're duplicating the source of truth — stop and reference the ID instead.
```

---

## Notes

- Write the snapshot immediately after completing the phase, before starting the next one.
- Include ALL files read — this is your audit trail.
- The "Open Questions" section is for things only the human can answer (product intent, compliance requirements, team decisions). Don't ask questions you could answer by reading more code.
- Strengths are mandatory. If you found zero strengths, you didn't look hard enough.
