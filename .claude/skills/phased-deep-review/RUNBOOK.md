# Runbook

Follow these steps in order. Do not skip ahead. Do not read code before step 4.

---

## 0. Auto mode (optional, opt-in per invocation)

**Trigger.** The user invokes the skill with `auto`, `--auto`, or an explicit phrase like "auto mode" / "no gating between phases." Examples: `/phased-review auto`, `/phased-review --auto bmad/...`, "do a phased review, auto mode, on this branch vs main."

**Effect.** The per-phase human gates in §1 and §4f are removed:

- §1 (Orient) — instead of stopping for the human's priority list, the model self-prioritizes (based on the PR description, recent commits, and risk heuristics: financial/data-loss/auth layers first, infra second, docs/tests last), writes the proposed phase plan to `AI_REVIEW/meta/review-process.md`, and proceeds directly into §2 → §3 → §4.
- §4f (per-phase report) — the model still writes the snapshot and emits the brief report to the conversation, but does NOT wait for acknowledgment. It moves straight into the next phase.

**Effect NOT applied — the GitHub-post gate (§6e) is preserved.** Auto mode runs Stage 1 end-to-end and stops at the Stage 2 draft. Posting to GitHub still requires explicit human approval. Rationale: posting is hard to reverse and externally visible — see "Rules That Override Everything" #3.

**Everything else still applies.** All other procedures hold under auto mode:

- Write to disk after every phase (recovery point — critical when running unattended).
- Sibling sweep before moving on from a finding (§4d).
- A blocker does not end the review — complete every agreed phase (top of §4).
- Cross-layer tracing (§4c) and drift checks (§4c) — auto mode does not lower the rigor bar, only removes the wait.

**At the end of Stage 1 in auto mode**, give a single summary report covering all phases and stop. The human reviews `AI_REVIEW/` at their own pace, then either approves a Stage 2 draft pass or applies findings directly.

When auto mode is NOT invoked, the rest of this runbook governs as written.

---

## 1. Orient

Run these commands to understand the PR scope:

```bash
git diff --stat main...HEAD
git log --oneline main...HEAD
```

Count changed files. Identify which layers are touched (frontend, backend, infrastructure, tests, docs). Do NOT read the actual file contents yet.

Report to the human:
- "This PR touches {n} files across {layers}."
- "Here's my proposed phase breakdown: {list}."
- "What matters most to you? What should I look at first?"

**STOP. Wait for the human to respond before continuing.**

**Auto mode exception (§0):** if the invocation included `auto` / `--auto`, skip the stop. Self-prioritize using the risk heuristic in §0 (financial/data-loss/auth first, infra second, docs/tests last), report the chosen ordering to the conversation as a one-paragraph summary, and proceed to §2 without waiting.

---

## 2. Agree on Phases

Based on the human's response, finalize:
- Phase execution order (letters: A, B, C, etc.)
- What each phase covers
- Anything to skip ("tests are in flux, skip coverage audit")
- Deployment context ("this is dev/sandbox only" vs. "this goes to prod")

Write the agreed phase table to `AI_REVIEW/meta/review-process.md`.

---

## 3. Create the Directory Structure

At the output path the human provided, create:

```
AI_REVIEW/
├── ISSUES.md                   # Index table: one line per issue, all severities (see step 4d)
├── meta/
│   └── review-process.md       # (already written in step 2)
├── findings/                   # Analytical record by domain (all severities, observations, strengths refs)
├── issues/                     # Standalone files for HIGH/CRITICAL only
├── questions/                  # Single-source ledger of open questions for the human (see step 4d)
│   └── open-questions.md       # Table — appended after every phase, status-tracked
├── strengths/
└── notes/
```

Initialize `questions/open-questions.md` from `questions-template.md` before starting Phase A. It is a single file you append to — never spread questions across multiple files.

---

## 4. Execute Phases (repeat for each phase)

For each phase, in order:

> **Common failure mode: stopping early on a blocker.** When you find a CRITICAL or HIGH (e.g., import-time `NameError`, broken auth path, lost data), the temptation is to file it and call the review done — "nothing else matters until this is fixed." This is wrong. A blocker pulls focus *away* from the MEDIUM/LOW pass, and MEDIUM/LOW items live in adjacent files (the same UoW, the same migration pair, the same Makefile) that you would have read anyway. LOW findings are **required output** for any PR larger than a one-file fix — they capture drift, hygiene, and contract-shape issues that compound across PRs. If a phase produces zero LOWs, that is a signal to re-read, not to ship.

### 4a. Predict (one paragraph)

Before reading any code for this phase, write 2-3 sentences in the snapshot about what you expect to find based on the diff stat and PR description. This is your calibration check.

### 4b. Read

Before reading any new code, **re-open `questions/open-questions.md`** and skim every row still marked `OPEN`. Many earlier-phase questions are answered by the code a later phase is about to read; if you don't have those questions in mind going in, you will read past the answer and have to re-discover it at Step 5a. As you read, when a `OPEN` row is answered, update it to `RESOLVED` immediately — don't batch.

Then read the changed files relevant to this phase. Also read surrounding context files when needed to trace a flow. Track every file you read.

### 4c. Trace

For each meaningful flow (auth, data persistence, deployment config), trace it end-to-end across layers. This is where AI adds the most value — don't review files in isolation.

**Drift check across artifacts.** At each layer boundary, compare what the **comments** claim, what the **tests** pin, and what the **DDL/types** enforce. Three-way drift between these is its own finding class — file it. Concrete examples that have shown up in real reviews:

- The docstring on a method says "raises if the row is immutable" but no test pins that path.
- A migration declares `JSONB NOT NULL` but the domain dataclass types the field as `dict | None` with a `None` default.
- A comment block in `orm.py` describes one JSONB-wrapping strategy at the top of the file and a contradictory one at the bottom.
- Tests assert a composite-index *name* but never exercise the *tiebreaker behavior* the index exists to support.

If you find drift, file the finding even if no single artifact is wrong on its own — the drift itself is the bug, because future readers will trust whichever artifact they read first.

### 4d. File Findings

**Internal ID format.** Issues internally use `{HIGH|MEDIUM|LOW|CRITICAL}-{Phase}.{N}` — full severity word, phase letter, dot, sequential integer per phase. Examples: `HIGH-A.1`, `MEDIUM-B.3`, `LOW-C.7`, `CRITICAL-D.2`. Use the full word, not abbreviations (`H`/`M`/`L`/`C`); the brevity is not worth the readability cost in cross-references, and the abbreviation `C` collides with phase letter `C` in mid-discussion. Question IDs follow the same shape with `Q` as the prefix (`Q-{Phase}.{N}`). These IDs are internal-only; external comments use a different scheme — see step 6c.

**`issues/` — the alarm list (HIGH and CRITICAL only)**

Write a standalone file to `issues/{INTERNAL-ID}-{short-name}.md` for each HIGH or CRITICAL finding — e.g., `issues/HIGH-A.1-downgrade-roundtrip.md`, `issues/CRITICAL-B.2-auth-bypass.md`. Use the internal phase-prefixed ID in the filename; the external `HIGH-1` / `CRITICAL-1` renumbering only happens at `PLAN.md` draft time (step 6c). Each file should be self-contained — a different engineer could pick it up and know what to do without reading the rest of the review.

**`findings/` — the analytical record (all severities, all observations)**

Add to `findings/{domain}.md` with severity tags. This is everything: positives, neutrals, open questions, and references to issues. MEDIUM and LOW issues live here only — they don't get standalone files in `issues/`. This is what you re-read when you come back months later and ask "what did we know about this code at review time?"

**Record cross-finding edges as you go.** When a finding has a relationship to another finding — same root cause, same change closes both, sibling at a different architectural layer, strengthened by a question's resolution — note it on the finding with a `→` line using one of these relation tokens:

- `→ siblings: LOW-X.N` — same shape question at a different architectural layer
- `→ root-cause: LOW-X.N` — fixing the named finding dissolves this one
- `→ dissolves-with: HIGH-X.N` — the same change closes both
- `→ strengthened-by: Q-X.N` — a question's resolution increases this finding's weight

Use the tokens consistently — they roll up into `findings/relationships.md` at step 5d, which is the primary input to the GitHub-comment draft at step 6b. Free-form prose works for nuance, but the token line is what a fresh AI doing step 6 scans for. If you only learn about the edge mid-write (e.g., Phase D reads code that turns Phase A's LOW into a sibling pair), add the token to *both* sides.

**`strengths/` — what's working well**

Add to `strengths/{area}-strengths.md`.

**`questions/open-questions.md` — the open-question ledger (single source for the human)**

Every open question gets a row in `questions/open-questions.md` *immediately* when you raise it. Use ID `Q-{Phase}.{N}` (e.g., `Q-A.1`, `Q-B.3`). Each row carries a status (`OPEN` / `RESOLVED` / `DEFERRED`) and, when resolved, a one-line resolution noting how (e.g., "Phase B confirmed via `orm.py:128`").

See `questions-template.md` for the ledger table format and ID/status conventions. Use that format — do not invent your own.

**You may also list questions in `findings/{domain}.md` and `notes/phase-{X}-snapshot.md` for local context, but those listings reference the ledger by ID — they are NOT the source of truth.** The ledger is. This matters because by the final pass, conversation context will have compressed and the ledger is the only place that survives intact with status.

When a later phase answers an earlier phase's question (very common — Phase B reading the ORM resolves a Phase A question about the migration), update the row to `RESOLVED` with a one-line resolution. Do not delete resolved rows — they are the audit trail.

**Sibling sweep — before moving on from a finding.** For every finding you file, before you move on, ask: *does the same shape exist anywhere else in the diff?* Grep for it. If the listener's raise message omits the row id, every raise site needs the same check. If one Makefile target is missing `.PHONY`, all of them need it. If `published_by` allows a `None` default at the domain layer, `activated_by` probably does too. Sibling pairs are the single highest-yield pattern in cross-layer review and the single most common thing that gets missed when a reviewer files a finding and immediately moves on.

Common shapes worth sweeping for after the first one is found:

- **Raise/log messages that name types but omit row identifiers** — once one is found, sweep all raise/log sites in the touched modules.
- **Type unions that disagree across layers** (`dict` vs `dict | list` vs `dict | None`) — once one mismatch is found, compare the type at the dataclass, the UoW signature, the repository write path, and the DDL.
- **Missing DB constraints paired with missing domain validation** — a NOT NULL column with a `None` default in the dataclass usually has a sibling: no CHECK on related columns, no app-layer validator.
- **Naming conventions enforced inconsistently** — one named PK on an old table, an unnamed PK on a new one. One `.PHONY`, several without.
- **Tests that pin one half of a contract** — if `test_X_raises` exists for one path, the symmetric path (`test_Y_raises`) often doesn't.

**Cross-PR consistency check.** When the current PR touches a module that a recent PR also touched, compare the new code against the analogous code in the recent PR. If pt1 narrowed a field's type to `dict`-only and pt2 widens it to `dict | list`, that divergence is a finding regardless of which version is "right" — at minimum it's a question for the author. The same applies to constraint naming, raise-message format, test-naming patterns, and migration structure across a series.

**Before filing any issue**, ask yourself: "Is there any way I'm wrong? Could this be intentional?" If the answer requires human domain knowledge, flag it as an open question rather than asserting it's a bug.

### 4e. Write Snapshot

Write `notes/phase-{letter}-{area}-snapshot.md` covering:
- Files examined (with paths)
- Architecture/flow trace
- Findings (good and bad)
- Open questions raised or resolved this phase — **reference by ID only** (`Q-{X}.N`), do not duplicate the question text from the ledger
- Coverage gaps for later phases

See `snapshot-template.md` for the format.

### 4f. Report to Human

After each phase, give the human a brief summary:
- "Phase {X} complete. Found {n} issues ({severities}). {one sentence on the biggest thing}. Open questions: see `questions/open-questions.md` (added Q-{X}.1..Q-{X}.N this phase; resolved Q-{prior}.M from earlier phases). Ready for phase {Y}?"

Reference the ledger by file path, not by re-listing every question inline — the human can read the ledger if they want the full set, and the message stays brief.

**A HIGH or CRITICAL in this phase does not change the plan.** Continue to the next phase as agreed. Stopping the review on a blocker is the failure mode called out at the top of step 4 — name the blocker in the summary, then ask to proceed to the next phase as normal.

**Wait for the human to acknowledge before starting the next phase.**

**Auto mode exception (§0):** still emit the phase summary to the conversation and still write the snapshot to disk, but do NOT wait. Move directly into the next phase's §4a (Predict).

---

## 5. Summarize

After all phases are complete:

### 5a. Triage the questions ledger

Re-read `questions/open-questions.md` end-to-end. For every row still marked `OPEN`:

- If a later phase produced enough information to answer it without human input, mark `RESOLVED` with the one-line resolution.
- If it's no longer relevant (e.g., the code path was deleted in a later commit you read), mark `DEFERRED` with a one-line reason.
- Anything still `OPEN` after this triage is genuinely awaiting the human and becomes the question set for Stage 2.

This is the moment the ledger pays off: one file, one read, full picture. Don't skip the triage — `OPEN` rows that should have been `RESOLVED` will get re-asked of the author and waste their time.

### 5b. Write the issues index

Write `ISSUES.md` at the AI_REVIEW root. This is a single table — one line per issue across all severities. Link to the standalone file for HIGH/CRITICAL, or to the relevant findings file for MEDIUM/LOW. Format:

```markdown
# Issues Index

| # | Severity | Issue | Location |
|---|----------|-------|----------|
| 1 | HIGH | [Short description](issues/HIGH-1-short-name.md) | file.py:NN |
| 2 | MEDIUM | Short description — see [findings/domain.md](findings/domain.md) | file.py:NN |
```

This gives the reader the "what broke" view without opening multiple files.

### 5c. Write the summary

Write `findings/summary.md` with:
- One-paragraph verdict (is the PR safe to ship?)
- Critical/High issue count
- Count of remaining `OPEN` questions in the ledger (link to `questions/open-questions.md`)
- Top 3 strengths worth preserving
- **Fix order — as bundles when items cluster, otherwise an ordered list.** A bundle is "one change closes findings X, Y, Z" (e.g., a single revert that dissolves a HIGH and a MEDIUM together, or a structured-payload refactor that closes three message-format LOWs at once). Name the bundle, list its members, explain what closes them. When findings genuinely stand alone, an ordered list is fine — don't manufacture bundles for findings that don't cluster.

### 5d. Write `findings/relationships.md`

If `findings/{domain}.md` files recorded any cross-finding edges (the `→` token lines from step 4d), roll them up into a single `findings/relationships.md`. **Skip this step entirely if no edges were recorded** — a small review with genuinely standalone findings doesn't need an empty file.

**Group by relation type, not by finding.** This keeps the file scannable as the finding count grows; on a 30-finding review, "all the dissolves-with edges in one place" is far more useful than 30 per-finding rows that each list one edge. Format:

```markdown
# Cross-finding relationships

## dissolves-with (one change closes multiple findings)
- HIGH-C.1 + MEDIUM-C.1 — both closed by reverting `orm.py:142-150` to plain `JSONB`.

## siblings (same shape at different architectural layers)
- LOW-A.1 ↔ LOW-D.1 — `dict | list` over-broad union appears on the dataclass *and* the UoW.publish signature.
- LOW-C.1 ↔ LOW-D.2 — raise message lacks row id at both the listener and repo-override layers.

## root-cause (fixing one dissolves others)
- LOW-A.2 → LOW-C.1, LOW-D.2 — giving `ImmutableRecordError` a structured `(record_type, record_id)` payload makes the message-format LOWs moot.

## strengthened-by (question resolution increases finding weight)
- LOW-B.1 ← Q-B.1 RESOLVED negative — confirmed there is no app-layer validation of `*_by`, so the DB CHECK is the only possible defense layer.
```

This file is the primary input to step 6b. A fresh AI doing the GitHub draft reads it before filtering — the relation structure prevents siblings from getting separated, dependency chains from getting broken across review surfaces, and bundles from getting renumbered apart.

---

## 6. (Optional) Stage 2 — GitHub Comments

Only if the human asks for GitHub PR comments:

### 6a. Create comment structure

```
AI_GITHUB_COMMENTS/
├── plan/
│   ├── PLAN.md
│   └── user-guidance/
└── output/
```

### 6b. Filter findings

The source for the GitHub review is three places:
1. `findings/` + `issues/` — the issues to file as inline comments / review-body items.
2. `questions/open-questions.md` — every row still `OPEN` after step 5a triage becomes a question to ask the author. These get folded into the review body (or as inline comments anchored to the relevant `file:line` if the question is local).
3. `findings/relationships.md` (if present) — the cross-finding edges from step 5d. **Read this before applying filters.** Findings linked by `dissolves-with` should be presented as a bundle, not split across surfaces; siblings at adjacent layers should be paired in one inline thread when the diff allows; a `root-cause → symptoms` chain should fold the symptoms into the root-cause comment rather than filing every symptom as a peer. Filtering and grouping decisions on one finding may depend on what's happening to its sibling.

Apply `filtering-rules.md` with the following overrides:

**Always include:**
- Security findings (all)
- Bugs (all severities) — the human reviewer decides if they're blocking, not the AI
- Silent data loss

**LOW severity items** go in a `<details>` block at the end of the review body:
```markdown
<details>
<summary>Low-severity observations (N)</summary>

- **Short title** — `file.py:NN` — one-sentence description
- ...

</details>
```

**Exclude:** UX nitpicks, style preferences, "would be nice" hardening that isn't a bug.

**What qualifies for the LOW `<details>` block.**

A LOW item belongs in `<details>` if it has *either*:

- **A possible action the author could take** (add a naming convention, fix a small foot-gun, relocate a misplaced test, etc.), or
- **Useful information the author may not have intended** — a behavior that surprises, or an interaction with a future plan they may have missed, **stated as an observation, not as a question**.

**Confirmation-of-intent items do NOT belong in `<details>`.** If you need an answer before you can approve — even a small one like "did you mean to make `name` nullable?" — that is a *question*, and questions surface where they get visibility: as inline threads anchored to the relevant `file:line`, or in the review body's "Questions for the author" section. Putting them in collapsed `<details>` has two failure modes, both bad:

- **Buried:** the answer never comes; the block was collapsed by default and the author never expanded it.
- **Polluted:** if confirmation-of-intent items DO get answered from inside `<details>`, future readers learn that the block contains things they need to act on — degrading the "lower priority, FYI" framing for every other LOW.

If a finding has both a confirmation-of-intent question *and* a low-priority observation dimension, file the question (it goes to the questions surface) and either drop the LOW twin or rewrite it as a non-question observation.

If *neither* qualifying criterion applies — pure preference with no action path and no genuine information value — **cut the item entirely**. A noisy `<details>` block teaches readers to skip it; that destroys the signal it exists to carry.

The block keeps its plain framing (`Low-severity observations (N)`) and direct voice. Soft "you might consider…" framing is its own kind of noise; if a thing is worth surfacing, state it.

### 6c. Draft the review

Write `PLAN.md` with:
- Review body (lead with what's correct, then flag what breaks)
- Inline comments (file:line + exploit/failure path)
- What was excluded and why
- An **`## Internal cross-reference (not posted)` section at the bottom** — see "External numbering" below.

**External numbering: severity-N IDs only; phase prefix stays internal.**

Inside `AI_REVIEW/`, findings are tagged with phase-prefixed IDs (`MEDIUM-A.1`, `LOW-B.3`, `Q-D.1`) so cross-references between findings, snapshots, and the ledger are unambiguous. **Externally** — `PLAN.md` and every GitHub comment — renumber to a global per-severity count using full severity words: `HIGH-1`, `MEDIUM-1`...`MEDIUM-N`, `LOW-1`...`LOW-N`, `CRITICAL-1`.

Why both:

- **Severity prefix is the signal.** It primes the author about how blocking the item is and gives them a unique handle for fluid discussion ("addressing MEDIUM-7 now, ping for re-review when HIGH and MEDIUM are closed").
- **Phase prefix is internal noise externally.** `MEDIUM-A.1` tells the author nothing about what to fix; it tells the reviewer which phase surfaced it. Useful to us, useless to them — and a fresh AI reading "MEDIUM-A.1" in a GitHub comment will either ignore it as noise or hallucinate a bigger taxonomy it should follow.

**Numbering rules for the external count:**

- Number in filing order (Phase A items first, then B, etc.) so the count is stable across review revisions.
- **Skip RESOLVED items.** If a finding was answered during review (e.g., `MEDIUM-A.4` was resolved by Phase B reading more code), don't include it in the external count — there's no ask, and including it inflates the apparent fix-list. Internal record keeps the row for audit.
- Question IDs (`Q-A.1` etc.) are NOT externalized. Questions fold into inline threads or the review body; they don't need their own ID space externally.

**The cross-reference section in `PLAN.md`.** End the file with:

```markdown
## Internal cross-reference (not posted)

| External | Internal | Where filed | File:line |
|----------|----------|-------------|-----------|
| HIGH-1 | HIGH-A.1 | issues/HIGH-A.1-… | …/alembic-gate.yaml:58-83 |
| MEDIUM-1 | MEDIUM-A.1 | findings/migrations.md | …/alembic-gate.yaml |
| ... | ... | ... | ... |
```

The human reviewer uses this table to trace any GitHub thread back to `findings/` or the ledger. It never posts to GitHub; it lives in `PLAN.md` as a private companion artifact.

### 6d. Sensitivity check

Scan the draft against `sensitivity-rules.md`. No account IDs, internal URLs, secrets, or PII.

### 6e. Get approval

Tell the human: "Review draft is at `PLAN.md`. Read it and tell me to post, or tell me what to change."

**Do not post without explicit human approval.**

### 6f. Post

Post via MCP in this exact order — **body first, inline comments second**. Reversing the order breaks the grouping.

**Step 1 — Review body** (`add_issue_comment`, `issueNumber` param):
Post the review summary to the Conversation tab first.

**Step 2 — Inline threads** (`add_review_comment`, `pullNumber` param):
Post each inline comment after the body. Requires `commitId` (full 40-char SHA), `path`, `line`, `side: "RIGHT"`. Repeat for each thread; they cannot be batched.

Posting body first then inline produces a **single formal review** in the GitHub UI — summary on Conversation, inline threads grouped beneath it. See `docs/context/tools/mcp/github.md` for the full recipe.

Write confirmation + URLs to `output/review-posted.md`.

**Attribution — MANDATORY on every message pushed via MCP:**

- Review summary (Conversation tab) and each inline thread comment must begin with:
  ```
  _**Reviewed And Posted by Claude**_
  ```
- Responses to comments posted by others must begin with:
  ```
  _**Response by Claude**_
  ```

No exceptions. Every message Claude posts to GitHub must be visually attributed.

---

## 7. (Optional) Stage 3 — Author replied

Trigger: the author posts replies to inline threads or the review body. Before drafting any response, work through this section.

The point of this stage is not to confirm receipt. It is to verify that the claimed fixes match the new code, surface anything the pivot introduced, and update the analytical record so the next reviewer (often you, weeks later) can pick up cold. Skipping the verification work because "they addressed everything" is the most common failure mode — see "The all-yes trap" at the end of this section.

### 7a. Create the response directory

For the Nth response round (typically N=2 for the first round of replies):

```
AI_GITHUB_COMMENTS_{N}/
├── plan/
│   ├── EXPECTATIONS.md      # frame for evaluating the author's replies (write before reading them in depth)
│   ├── VERIFICATION.md      # per-thread, what you checked in the new commit(s)
│   ├── RESPONSES.md         # drafted replies — per-thread + a closing comment
│   └── user-guidance/
└── output/
    └── responses-posted.md  # URLs after posting
```

If a third response round happens, create `AI_GITHUB_COMMENTS_3/`, and so on. Do not overwrite or extend `AI_GITHUB_COMMENTS_1/` — each round is its own auditable artifact.

### 7b. Read every reply before drafting any response

Same shape as §4b. The author's reply on one thread can change your understanding of another thread (a pivot in MEDIUM-X may resolve LOW-Y, or expose a new finding the reviewer hadn't filed). Reading linearly and drafting as you go forfeits this.

### 7c. Write EXPECTATIONS.md (before reading replies in depth)

Before reading the replies in depth, write what an **ideal**, **adequate**, and **concerning** reply would look like for each thread. This is your calibration check, equivalent to §4a's "Predict" step. It exists to prevent the rubber-stamp reflex.

Format (one row per thread):

| ID | Our ask | Ideal reply | Adequate | Concerning |
|----|---------|-------------|----------|------------|
| HIGH-1 | … | … | … | … |

Then, after re-reading the replies in depth, append a **"What we got"** column and a **"Verify in commit(s)"** column noting what you need to check before approving the thread.

**Bulk replies and multi-commit fixes are normal — adjust the columns accordingly.**

The author may not reply per-thread. They commonly:

- Drop one issue comment summarizing all the LOW-tier items at once (especially when the LOWs were filed together in a `<details>` block per §6b — there is no per-thread surface to reply to).
- Split a single fix across multiple commits — one for the rename, another to update the test, a third for a follow-up tweak surfaced during local verification.
- Fold a third reviewer's parallel finding into the same fix (see §7e for the "parallel-reviewer pivot" branch).

When this happens:

- **Cite the bulk comment as the reply source.** "What we got" should link to `#issuecomment-<id>` rather than a per-thread URL when there is no per-thread reply, and quote the row-relevant sentence verbatim. If a reply ends mid-sentence (truncation by client, paste, or accidental Enter), do not infer — file an `OPEN` row in `questions/open-questions.md` and ask in the closing comment. See §7d.
- **Verify across every commit that touches the row.** "Verify in commit(s)" accepts a list. A LOW-5-class item ("rename + test bonus") may legitimately span two commits; record both with their respective `file:line`. The verification work is one row, not two.
- **Group rows by the bulk-reply structure when the author did.** If the author said "LOW-3/4: Tightened actor fields and added validators," keep those rows adjacent in EXPECTATIONS.md so the verification reads as one motion, not two.

### 7d. Verify, don't trust

For every "addressed in <commit>" claim, pull the commit and confirm the fix matches the description. Quote the specific `file:line` you verified.

This is the analog of §4c "trace across layers." A thumbs-up that isn't grounded in actual code reading is worse than no reply — it teaches the author that AI review is signature-based.

Record per-thread verification notes in `VERIFICATION.md`:

```markdown
### HIGH-1 — alembic-gate downgrade round-trip
**Author claim:** addressed in <commit>; <one-line summary of their fix>.
**Verified:** ✓ <file:line> implements <what>; <other file:line> covers <what>.
**Concerns:** <none / specific concern with file:line>.
**Status:** RESOLVED. Will be marked resolved in `findings/<domain>.md` and `ISSUES.md`.
```

**Refactor branch-by-branch.** When the author refactors a function in response to a non-functional concern (perf, recursion depth, readability), trace each branch of the refactor against the same branch of the original. The tests almost certainly only cover the happy path that motivated the refactor; the divergent edge cases are where the bug lives. A "behaviorally equivalent for valid inputs" claim is not enough — confirm equivalence on malformed inputs too, or file a question.

**MCP-tool truncation.** If an MCP tool reply shows `(truncated, N more chars)` or otherwise looks cut off mid-sentence, do not infer the missing content from code state alone — that path leads to false RESOLVED rows. Instead:
1. Surface the truncation to the human verbatim (quote the cut-off tail).
2. Ask them to paste the full reply.
3. Only then update the verification status.

We do not currently have a `gh`-scoped token to fetch the full body via the GitHub CLI, so the human is the only authoritative source. If the truncation is unrecoverable, log the affected thread as `OPEN` in `questions/open-questions.md` and reference it in the closing comment as "awaiting clarification" rather than guessing.

**Truncation-aware claim handling.** Even with the human's paste, treat truncated claims with extra suspicion: the part you couldn't see may have qualified or contradicted the part you could. Re-read the full text top-to-bottom before recording RESOLVED.

### 7e. Treat big pivots as mini-reviews

Pivots come in two shapes that have different audit-trail rules. Distinguish them.

**Author pivots.** The author goes beyond what was asked — deletes a class, restructures a workflow, fixes an originally-deferred item. The pivot can introduce new findings the original review didn't anticipate. The pivot earns a small fresh look (not a full re-review): "is anything in the codebase still relying on the old contract? Does the new contract carry forward to downstream PRs?" Credit the author in the closing comment ("Gifts" section).

**Parallel-reviewer pivots.** A third reviewer (an AI bot like `octane-ai-reviewer[bot]`, a separate human reviewer) filed a finding the author addressed in the same push. Two distinct cases:

1. *The parallel reviewer caught a sibling we missed.* This is a sibling-sweep gap (per §4d) and is **load-bearing for our calibration loop** — it tells us our shape-based sweep didn't cover everything it should have. Log it explicitly in our `findings/` record so the next reviewer learns from the miss. In the closing comment, credit the third reviewer; do **not** re-file the same finding to the author (do not duplicate asks; the author already addressed it).
2. *The parallel reviewer caught something genuinely outside our scope.* Verify the author's fix the same way you verify ours (one mini-review pass). Credit the third reviewer in the closing comment.

If any pivot — author or parallel-reviewer — reveals a *new* issue not yet addressed, file it as a new finding in `AI_REVIEW/findings/` under the same numbering convention (`{SEVERITY}-{Phase}.{N}`), and surface it in the response — either as a fresh inline thread or as part of the closing comment.

**Round-{N} audit additions in `ISSUES.md`.** Items surfaced in round N (sibling-sweep misses, parallel-reviewer gifts, anything that wasn't part of our original review's external count) go in their own subsection at the bottom of `ISSUES.md`:

```markdown
## Round-{N} audit additions

(Items surfaced when verifying author's round-{N} push; logged for the analytical record. Not part of our original review's external count, and not items we filed back to the author.)

| # | Severity | Issue | Location | Status @ `<HEAD>` | Surfaced by |
|---|----------|-------|----------|-------------------|-------------|
| 20 | LOW (sibling-sweep miss) | … | … | RESOLVED — `<commit>` | octane-ai-reviewer[bot] |
| 21 | MEDIUM (gift) | … | … | RESOLVED — `<commit>` | octane-ai-reviewer[bot] |
```

The `Surfaced by` column is mandatory: it distinguishes "we caught this on a sweep" from "a parallel reviewer caught it and we logged it for calibration." Numbering continues from the original ledger (no separate counter) so cross-references stay unambiguous.

### 7f. Draft replies — per-thread + one closing comment

**Per-thread replies.** Each carries the `_**Response by Claude**_` attribution prefix (per §6f). Each is short and grounded — cites the specific `file:line` you verified, acknowledges any pivot that exceeded the ask, flags any concern you found during verification.

**Closing comment** (one issue comment on the Conversation tab). The audience is a busy author who has already shipped — they need to know in the first three lines (a) whether they're cleared to merge and (b) what, if anything, they have to do next. Everything else is supporting material.

Lead with the lede. Bury the metadata. Concretely, structure the comment in this order:

1. **Verdict** (one line, on its own). `**Verdict: cleared.**` / `**Verdict: cleared pending Q-R2.1.**` / `**Verdict: re-review needed — see HIGH-X below.**`
2. **Action items** (only if any). Numbered list of things the author must do: answer a question, file a Jira ticket for a deferred MEDIUM/HIGH, fix a regression introduced by a pivot. If there are no action items, write "No action items." and skip to the details block. Do not pad.
3. **`<details>` block** — everything else. Verification table, deferred-items list, gifts, sibling-sweep notes. The reader should be able to merge confidently without expanding it. Title the summary `<summary>Verification detail (verified at HEAD <sha>)</summary>` so the reader knows what's hidden.

Template:

```markdown
_**Response by Claude**_

**Verdict: <cleared / cleared pending Q-X / re-review needed>.**

**Action items:**
1. <single sentence per item, with the thread or question id>
2. ...

(Or, if none: "No action items.")

<details>
<summary>Verification detail (verified at HEAD <sha>)</summary>

#### Verified ✓

| ID | What was asked | Verified at |
|----|----------------|-------------|
| ... | ... | `file:line` |

#### Deferred (accepted)

- **<ID>** — <one-line rationale>. <Jira link if MEDIUM/HIGH per §7g.>

#### Gifts (above the ask) — credit

- **<ID>** — <what they did beyond the ask>.

#### Sibling-sweep gaps (this round)

- <If a parallel reviewer caught a sibling we missed, log it here. Per §7e, do not re-file as a new ask.>

</details>
```

Two things to call out about the shape:

- The **verdict line is mandatory**, even when "cleared" with no action items. It is the one thing a reader cannot infer from a closed details block.
- The **action items section is mandatory**, including when empty (write "No action items"). The absence of a section is ambiguous — "did they forget to write it, or are there none?" — so the explicit empty case removes the ambiguity.

Anything that is not a verdict or an action item is metadata. Metadata goes in the `<details>` block. If you find yourself wanting to surface a "gift" or a "sibling-sweep miss" above the fold, ask: does the author need to do anything with this right now? If no, it goes in the details. The audit trail lives in `AI_REVIEW/`, not in the closing comment.

**Internal IDs stay internal.** Our analytical taxonomy — phase letters (`A`, `B`, `C`), phase-prefixed finding IDs (`MEDIUM-D.1`, `LOW-A.3`), round questions (`Q-R2.1`, `Q-A.2`), audit-addition row numbers (`#20`, `#21`) — exists for our `AI_REVIEW/` records. The author does not have this taxonomy and we never published it. **None of these tokens may appear in a posted GitHub comment, in any section.** Refer to items by:

- the function/file/line they touch (`the terminal short-circuit fix in unit_of_work.py:14-27`),
- a short content phrase (`the post-terminal recursion question`),
- a link to the GitHub thread or comment where the item was raised (`the question raised in {comment-url}`),
- or the original review's external numbering if one exists and was previously posted (`LOW-3`, `MEDIUM-1` — the un-phased severity-only IDs that *were* on the original review body).

If a draft mentions `Q-`, `MEDIUM-X.Y`, `LOW-X.Y`, or `#NN` outside of `AI_REVIEW/` files, it is not ready to post. Re-read before approving.

**Scale the template to the content.** The verdict-first / `<details>` shape exists for closing comments with multiple verifications. A re-review confirming a single fix does not need a `<details>` block, a verification table, or a "Deferred / Gifts / Sibling-sweep" stack — those sections become fluff when there is one row. For a single-fix re-review, a 3-5 line straight comment is the right shape:

```markdown
_**Response by Claude**_

**Verdict: cleared.** <One sentence acknowledging which question/finding from the prior round this resolves, by content not by internal ID.>

Verified <one-phrase description of the fix> at <file:line>; regression pinned at <test file:line>.
```

Use the full template when the closing comment is summarizing multiple threads at once. Use the tight shape when it is confirming a single follow-up. The verdict line and the action-items rule (state explicitly even when empty) still apply in both shapes.

**Close the loop on prior-round questions explicitly.** When a round verifies the resolution of a question raised in an earlier round (the "we asked, they answered, we verified" pattern), the comment **must** include a sentence acknowledging that the prior question is now resolved. The author asked something; not acknowledging the answer reads as cold or unilateral, even when the verification itself is fine. Refer to the prior question by its content (`the post-terminal recursion question`, `the FK-typing question`), not by internal ID. The verdict line is the natural place for this — append the acknowledgment to the verdict sentence, do not bury it in the verification bullets.

Failure mode to watch for: when stripping internal IDs from a draft (per the rule above), it is easy to delete the *whole* sentence containing the ID instead of rewording it. Before posting, re-read every prior-round question and confirm the comment closes the loop on each one — if the answer is "yes, in the verification bullets but not in plain English at the top," the draft is missing the loop-closer and needs one added.

### 7g. Acknowledge gifts; defer honestly

**Gifts:** when the author fixes more than asked, or surfaces a new bug they discovered mid-implementation, call it out explicitly in the closing comment. Both for credit and so the gift becomes shared, findable knowledge.

**Honest deferrals:** when the author justifies a decision by referencing other PRs or docs ("see PR #16's override pattern"), either pull the referenced material and verify, or state plainly that you are deferring to their read. Do not wave past it.

**Deferred items — ticketing rule.** When the author defers an item, the severity decides what gets tracked:

- **HIGH / CRITICAL deferral** → a Jira ticket **must** exist before the PR merges. Surface this in the closing comment: "Deferring HIGH-X to a follow-up — please file the Jira ticket and link it in this thread before merging." Do not treat a verbal deferral on a HIGH as sufficient.
- **MEDIUM deferral** → a Jira ticket **must** be filed. Same pattern in the closing comment ("please file the ticket"); merging without one is a process gap to flag.
- **LOW deferral** → no ticket required *unless* the LOW touches a bug, correctness, or safety concern (e.g., a LOW about an exception payload that obscures production debugging is fine to drop; a LOW about silent financial-value handling is not). Use judgment; when in doubt, ask the human before letting it lapse.

Capture the deferral in `findings/<domain>.md` with a `→ follow-up` token regardless of severity, so the audit trail records what was deferred and why. The Jira link (when one exists) goes on the same line.

### 7h. Update internal records

The response phase mirrors §5a's triage-the-ledger discipline:

- `AI_REVIEW/questions/open-questions.md` — every `Q-*` resolved by a reply gets marked `RESOLVED` with one-line resolution citing the GitHub thread URL.
- `AI_REVIEW/ISSUES.md` — every issue with a verified fix gets a status column update.
- `AI_REVIEW/findings/*.md` — append a "Resolution" subsection per finding, citing commit + `file:line`.

These updates are part of the response, not optional cleanup. The audit trail is the work.

### 7i. Sensitivity check, approval, post

Same as §6d–§6f:
- Sensitivity scan against `sensitivity-rules.md`.
- Get explicit human approval on `RESPONSES.md`.
- Post via MCP. Per-thread replies via `mcp__github__add_review_comment` with `inReplyTo` set to the original thread's comment ID; closing comment via `mcp__github__add_issue_comment`.
- Write `output/responses-posted.md` with all URLs.

---

### The all-yes trap

When the author addresses everything with no pushback, the temptation is to reply "thanks, looks good!" and close out. This is the most common failure mode of this stage. Why it's a trap:

1. **Pivots hide bugs.** "Removed the class entirely" sounds clean; "did the pinning test pin the right thing? Does the new contract get violated anywhere downstream?" is not a hostile question, it is the verification work.
2. **"Addressed in `<commit>`"** is a claim, not a verification. A reply that doesn't cite specific lines from the new commit is just trust by signature.
3. **Perfunctory replies train the author** that AI review is one-shot. A grounded second pass trains them that follow-through is real, which is where the value compounds across reviews.

The all-yes case is *lighter*, not *skippable*. Apply 7c–7h regardless. The closing comment can be short ("verified all N threads against `<commit>` at `file:line`; no follow-up needed; review cleared"), but it must be grounded.

---

## Rules That Override Everything

1. **Never read code before the human sets priorities.** Report scope, propose phases, wait. **Auto mode (§0)** lifts the wait: model self-prioritizes, writes the plan to disk, proceeds.
2. **Never start a new phase without reporting the previous one.** The human may redirect you. **Auto mode (§0)** lifts the wait but not the report — the snapshot still gets written, the summary still gets emitted; the next phase starts immediately.
3. **Never post to GitHub without explicit approval.** Write the plan, wait. **Auto mode does NOT bypass this gate** — posting is hard to reverse and externally visible.
4. **Write to disk after every phase.** Snapshots are your recovery point.
5. **Trace across layers.** A finding in one file that connects to behavior in another file is worth 10x more than a single-file observation.
6. **In response phase, verify before thumbs-up.** Cite `file:line` from the new commit, not author signature.
7. **A blocker does not end the review.** Complete every agreed phase. CRITICAL/HIGH does not absolve you of the MEDIUM/LOW pass — those items live in adjacent files you would have read anyway, and they are the most common things missed when an obvious blocker pulls focus. LOW findings are required output for any PR larger than a one-file fix; a phase that produces zero LOWs is a signal to re-read, not to ship.
8. **Sibling-sweep before moving on.** Every finding must be checked for siblings of the same shape elsewhere in the diff before you advance. Raise messages, type unions, missing constraints, naming conventions, and one-sided tests are the highest-yield shapes to sweep.
