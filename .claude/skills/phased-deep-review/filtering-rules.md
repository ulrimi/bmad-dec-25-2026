# Comment Filtering Rules

What goes into the GitHub PR review vs. what stays in internal findings.

---

## Include

### Security findings — all of them
Every security finding goes in. No threshold. If it touches auth, sessions, tokens, secrets, IAM, or deployment configuration, it goes in.

### Bugs that break the deployed environment
The bar: "if this PR ships as-is, does this cause broken behavior or a security hole?" If yes, include it.
- Auth flows that don't work end-to-end
- Missing guards that allow unauthenticated access
- Silent data loss with no error surfaced to user or operator
- Error messages that leak internal implementation details

---

## Exclude

### Nitpicks
Anything subjective, aesthetic, or "this could be cleaner." If a reasonable engineer could defend the current code, leave it out.

### UX issues
Real but not blockers. They belong in a follow-up ticket, not a PR review.

**Exception:** A single sentence at the end of the review body may list UX improvements as bullet points, framed as future work.

### Code quality preferences
Dead code that doesn't affect correctness, naming preferences, architectural opinions — unless they create a real maintenance hazard.

### "Would be nice" hardening
Rate limiting, security headers, private subnets, CMK encryption — good ideas but not blockers for a dev/sandbox deployment. File in a hardening backlog.

---

## Decision Tree

```
Is it a security issue?
  → YES: include

Does it break end-to-end functionality in the deployed environment?
  → YES: include

Is it silent data loss with no operator feedback?
  → YES: include

Is it a hardening gap that doesn't break current functionality?
  → NO: exclude (note in hardening backlog)

Is it a UX polish issue?
  → NO: exclude (aggregate into single UX sentence)

Is it a style/aesthetic/preference?
  → NO: exclude entirely
```

---

## Tone in Comments

- **Direct. No hedging.** "This will break X" not "this might potentially cause issues with X." For findings that name a real failure path — especially foot-guns the author may have missed — state the failure mode plainly in active voice. The `<details>` block (see `RUNBOOK.md` step 6b) is the place for soft observations; everywhere else, directness earns trust.
- For security: state the exploit path plainly.
- For bugs: state what breaks and in which environment.
- No praise in inline comments (save that for the summary body).
