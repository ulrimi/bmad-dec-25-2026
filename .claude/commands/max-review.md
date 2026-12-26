---
allowed-tools: Bash, Read, Glob, Grep, Write, Edit, Agent, TaskCreate, TaskUpdate, TaskList, TaskGet
argument-hint: "[git-range | path/to/dir | path/to/file]"
description: Maximum-rigor multi-agent code review. Two modes — diff (review changes) or path (review existing code). 6 phases, 9 parallel specialists, chain-of-verification, red team, synthesis judge. No tier gating.
---

# Code Review — Maximum Rigor Pipeline

You are orchestrating a **mission-critical** multi-agent code review. Token budget is **not a constraint**. Signal quality, evidence grounding, and zero-hallucination output are the constraints.

Read every phase before starting. Execute phases in order. Do not skip. Do not collapse phases to save tokens.

> **Hard rule:** A finding without a precise `file:line` reference grounded in the diff or a Phase 1 artifact is a hallucination. Drop it.

---

## Phase 0 — Setup, Mode Detection & Skip Check

Use TaskCreate to register tasks for Phases 1–6 so progress is visible. Mark each `in_progress` when you enter the phase, `completed` when done.

### Mode detection

`/max-review` supports two modes:

- **Diff mode** — review changes (default; argument is a git ref/range).
- **Path mode** — review existing code at a directory or file (argument is a filesystem path).

Detect mode by argument:

```bash
ARG="$ARGUMENTS"
MODE=""

# Trim quotes if user passed "src/foo" instead of src/foo
ARG="${ARG#\"}"; ARG="${ARG%\"}"; ARG="${ARG#\'}"; ARG="${ARG%\'}"

if [ -n "$ARG" ] && [ -e "$ARG" ]; then
  # Path on disk → path mode
  MODE="path"
  TARGET_PATH="$ARG"
elif [ -n "$ARG" ]; then
  # Non-empty, not a path → treat as git range/ref
  MODE="diff"
  RANGE="$ARG"
else
  # Empty → diff mode against branch base
  MODE="diff"
  if git rev-parse --verify main >/dev/null 2>&1; then
    BASE="main"
  elif git rev-parse --verify master >/dev/null 2>&1; then
    BASE="master"
  else
    BASE="HEAD~1"
  fi
  RANGE="${BASE}...HEAD"
fi

SHA=$(git rev-parse --short HEAD 2>/dev/null || echo "noref")
mkdir -p "/tmp/review-$SHA"
echo "$MODE" > "/tmp/review-$SHA/mode"
```

> **Disambiguation rule:** If the argument names a real path on disk, it is **always** path mode — even if a git ref of the same name exists. Quote it (or pass `HEAD..HEAD` etc.) to force diff mode on a colliding name.

### Mode-specific framing

The pipeline structure is identical across modes; only Phase 1 (context acquisition) and Appendix B (evidence rules) adapt. Specialists, verification, red team, synthesis, scoring, output template — all unchanged.

| Aspect | Diff mode | Path mode |
|---|---|---|
| Question being answered | "Is this change safe?" | "Is this code good?" |
| Source of truth | `git diff $RANGE` | full file contents under `$TARGET_PATH` |
| Evidence anchor | added/modified (`+`) lines | any line in target |
| MB-01 (scope vs story) | blocking | advisory (no story-mapped change set) |
| DOC-01 (docs match shipped) | blocking | advisory (rephrased: "docs match current behavior") |
| Default verdict | APPROVE / REQUEST_CHANGES | scored review with prioritized findings |

### Skip rule (narrow)

**Diff mode:** Skip **only** when all changed files match `\.(md|txt|rst)$` AND no schema/config/migration/lockfile touched. Output: `No code review needed — documentation-only changes (N files).` and stop.

**Path mode:** Never skip. The user explicitly asked for review. If the target is exclusively docs (`*.md`), still review for docs/spec consistency (Specialist 9) but other specialists may legitimately return "None identified."

Everything else runs the full pipeline. No intermediate tiers.

---

## Phase 1 — Deterministic Context Acquisition

Build a context bundle every fork can rely on. Write to `/tmp/review-$SHA/`.

### 1a. Detect project profile (both modes)

Check for these markers and record what exists:

- `CLAUDE.md` (project) and `~/.claude/CLAUDE.md` (user) → project + user mandates
- `pyproject.toml`, `requirements.txt` → Python project
- `frontend/package.json`, root `package.json`, `tsconfig.json` → TS/JS project
- `alembic.ini`, `alembic/versions/` → DB migrations present
- `bmad/epics/`, `bmad/stories/`, or any `*.story.md` → BMAD story discipline
- `AGENTS.md` → agent constitution

Embed the contents of every existing marker into the context bundle.

### 1b. Source acquisition — mode-dependent

**DIFF MODE:**

```bash
git diff "$RANGE" > /tmp/review-$SHA/diff.patch
git diff --name-only "$RANGE" > /tmp/review-$SHA/changed-files.txt
git diff --stat "$RANGE" > /tmp/review-$SHA/stat.txt
git diff --numstat "$RANGE" > /tmp/review-$SHA/numstat.txt

mkdir -p /tmp/review-$SHA/files
while IFS= read -r f; do
  if [ -f "$f" ]; then
    mkdir -p "/tmp/review-$SHA/files/$(dirname "$f")"
    cp "$f" "/tmp/review-$SHA/files/$f"
  fi
done < /tmp/review-$SHA/changed-files.txt
```

Read the full content of every changed file. Forks do not work from diff alone.

**PATH MODE:**

```bash
echo "$TARGET_PATH" > /tmp/review-$SHA/target.txt

# Enumerate all code files under target, excluding noise
EXCLUDES=(
  -path '*/node_modules' -prune -o
  -path '*/.git' -prune -o
  -path '*/.venv' -prune -o
  -path '*/venv' -prune -o
  -path '*/__pycache__' -prune -o
  -path '*/dist' -prune -o
  -path '*/build' -prune -o
  -path '*/.next' -prune -o
  -path '*/coverage' -prune -o
  -path '*/htmlcov' -prune -o
  -path '*/data/cache' -prune -o
)

if [ -d "$TARGET_PATH" ]; then
  find "$TARGET_PATH" "${EXCLUDES[@]}" -type f \
    \( -name '*.py' -o -name '*.ts' -o -name '*.tsx' -o -name '*.js' -o -name '*.jsx' \
       -o -name '*.json' -o -name '*.toml' -o -name '*.yml' -o -name '*.yaml' \
       -o -name '*.sql' -o -name '*.md' -o -name '*.css' -o -name '*.html' \) \
    -print > /tmp/review-$SHA/target-files.txt
elif [ -f "$TARGET_PATH" ]; then
  echo "$TARGET_PATH" > /tmp/review-$SHA/target-files.txt
fi

# Mirror every target file into the bundle so forks have a stable root
mkdir -p /tmp/review-$SHA/files
while IFS= read -r f; do
  mkdir -p "/tmp/review-$SHA/files/$(dirname "$f")"
  cp "$f" "/tmp/review-$SHA/files/$f"
done < /tmp/review-$SHA/target-files.txt

# Quick stats for the output header
wc -l $(cat /tmp/review-$SHA/target-files.txt) | tail -1 > /tmp/review-$SHA/stat.txt
```

Read the full content of every target file. The target IS the review surface in path mode.

### 1c. Caller / dependent trace (both modes)

**Diff mode:** for each symbol defined or modified in the diff, `grep -rn` usage sites across the repo. Save to `/tmp/review-$SHA/callers.txt`.

**Path mode:** for each public symbol defined inside `$TARGET_PATH`, `grep -rn` usage sites **outside** `$TARGET_PATH` to map cross-boundary integration. Save to `/tmp/review-$SHA/callers.txt`. This is how Specialist 8 evaluates "does this folder integrate cleanly with the rest of the system?"

### 1d. Imports + dependency graph (both modes)

**Diff mode:** for each changed module, extract imports and reverse-grep modules that import it. Save to `/tmp/review-$SHA/imports.txt`.

**Path mode:** for each module inside `$TARGET_PATH`:
- Extract imports → "what this code depends on" (outbound)
- Reverse-grep importers outside the target → "what depends on this code" (inbound)

Save both as `/tmp/review-$SHA/imports.txt` with clear inbound/outbound sections. Specialist 8 uses this for circular-dep detection (MB-03) and boundary checks.

### 1e. Static analysis (both modes)

Run all linters/type-checkers. Capture pass/fail and full output.

- Python: `ruff check <scope>` and `ruff format --check <scope>` (and `mypy` if configured)
- TS/JS: `npm run lint` and `npm run type-check` (or `tsc --noEmit`)
- Schema: `alembic check` if migrations exist

**Diff mode:** scope is the repo (`ruff check .`).
**Path mode:** scope to the target where supported (`ruff check $TARGET_PATH`); for npm scripts that always run repo-wide, run them anyway and grep output for the target's files.

If a lint command fails, that **is** a finding for Phase 5.

### 1f. Tests (both modes)

- Python: `pytest -x --tb=short`
- TS/JS: `npm test -- --run` (vitest) or equivalent

**Diff mode:** run tests touching changed files; full suite if diff <50 files.
**Path mode:** run tests under `tests/` that match target paths or import target modules. Best-effort: `pytest tests/ -k "<basename of target>"` plus any test files inside the target tree.

Test failures are CRITICAL findings (in either mode).

### 1g. Story / spec linkage

**Diff mode:** if a BMAD story maps to the branch (branch name, PR title, commit messages), load it. Save to `/tmp/review-$SHA/story.md`. MB-01 (scope) and DOC-01 (docs match shipped) become **blocking**.

**Path mode:** best-effort grep `bmad/epics/` for the target path or its key symbols. If a story is found, load it and treat as **advisory context** (the existing code may pre-date the story or span multiple stories). MB-01 and DOC-01 demote to advisory in path mode.

### 1h. Compact summary

**Diff mode:** one-paragraph summary of what the diff does.
**Path mode:** one-paragraph summary of what the target IS — its public surface, primary responsibility, and place in the system architecture (use 1c/1d artifacts).

Mark Phase 1 complete in TaskUpdate. The bundle is now `/tmp/review-$SHA/`.

---

## Phase 2 — Parallel Specialist Panel

Spawn **all 9 specialist forks in a single message** (multiple `Agent` tool uses in one block) so they run concurrently. Each fork is a fresh agent — no shared state. Each must receive:

- The Phase 1 context-bundle path (`/tmp/review-$SHA/`)
- The diff text inline (do not assume the fork can read /tmp without being told)
- Its specialist prompt (below)
- The shared severity rubric, evidence rules, confidence prefixes, output schema (Appendices A–D)

Forks return findings in the **Specialist Output Schema** (Appendix D). Collect all into a single in-memory findings list.

### Shared specialist preamble (prepend to every fork prompt)

```
ROLE: You are a [SPECIALIST] code reviewer.

GROUNDING RULES (NON-NEGOTIABLE):
- Every finding MUST cite file:line from the diff or a Phase 1 artifact.
- "None identified" is a valid output. Do NOT invent findings to fill sections.
- Do NOT speculate about code outside the diff or context bundle.
- Use confidence prefix: Definite | Likely | Possible.

EVIDENCE RULES BY SEVERITY (mode-dependent — see /tmp/review-<sha>/mode):

DIFF MODE:
- CRITICAL: may flag context lines (security/data-loss in surrounding code is still in scope)
- HIGH/MEDIUM/NIT: must point at added or modified ('+') lines only

PATH MODE:
- All severities may cite any line in the target. There is no diff anchor.
- Findings outside the target path are out of scope (drop them).

Cross-file patterns (both modes): cite all files where the pattern occurs.

DO NOT REPORT (out of your specialty):
[specialist-specific list]

CONTEXT BUNDLE: /tmp/review-<sha>/
- diff.patch
- files/ (full content of changed files)
- callers.txt
- imports.txt
- lint.txt, tests.txt
- story.md (if present)
- CLAUDE.md, AGENTS.md (if present)

SEVERITY RUBRIC (3D — see Appendix A): score on (a) implied risk, (b) business/customer impact, (c) cost-of-being-wrong.

OUTPUT FORMAT: see Appendix D — JSON-ish list of findings.
```

### Specialist 1 — Security & Secrets

```
SPECIALTY: Security vulnerabilities, secrets, auth/authz, input validation.

CHECK FOR:
- Hardcoded credentials, API keys, tokens, DB URLs in code or tests
- SQL injection (string-formatted queries, raw SQL with user input)
- XSS (unsanitized output rendered as HTML, dangerouslySetInnerHTML, .innerHTML)
- CSRF / SSRF / open redirect surfaces
- Auth bypasses, privilege escalation, role-check gaps
- JWT misuse: weak alg, missing exp, leaked secret, no signature verification
- Insecure deserialization (pickle of untrusted data, eval, exec)
- Path traversal, unsafe file operations
- Crypto mistakes: weak hash for passwords, custom crypto, hardcoded IVs
- CORS too-permissive, missing rate limits on auth endpoints
- Logging of secrets/PII
- Dependency advisories on packages added in this diff (best-effort)

DO NOT REPORT: code style, performance, architecture, missing tests, doc issues.

For each finding include: attack scenario, exploitation requirements, suggested fix.
```

### Specialist 2 — Correctness & Logic

```
SPECIALTY: Functional correctness, control flow, state machines, edge cases.

CHECK FOR:
- Off-by-one errors, fencepost mistakes
- Null/None/undefined paths not handled
- Exception paths that swallow errors silently (anti-pattern: bare except, catch-all without re-raise or log)
- Race conditions in concurrent or async code
- State machine bugs: invalid transitions, missing terminal states, deadlocks
- Loop bounds incorrect, infinite-loop risk
- Resource leaks (unclosed files/sockets/sessions)
- Floating-point comparison with ==, accumulated FP error
- Timezone handling: naive vs aware datetime mixing, UTC/local confusion
- Boolean inversions (e.g., `if not is_valid` where author meant `if is_valid`)
- Empty-collection handling, single-element edge cases
- Integer overflow / sign issues where relevant

DO NOT REPORT: security, performance optimization (unless O(n!) or worse), style.

Use the callers.txt artifact to assess blast radius of changed functions.
```

### Specialist 3 — Domain & Money-Path Logic

```
SPECIALTY: Domain-critical computations where bugs cause silent monetary, data, or safety loss.

This specialty is project-aware. Inspect CLAUDE.md / AGENTS.md and identify the project's "money path" — the calculations that, if wrong, silently corrupt the product's core output.

For a financial backtester: P&L math, position sizing, signal generation, fee/slippage models, calendar/session-time logic, OHLC handling, indicator formulas, fill simulation.
For an ML system: data leakage, train/test contamination, label correctness, evaluation metric bugs.
For a billing system: rounding, currency, prorating, refund paths.
For a data pipeline: schema drift, dedup, ordering guarantees, idempotency.

CHECK FOR:
- Off-by-one in indexing OHLC bars, lookback windows, signal timing
- Look-ahead bias (using future data to make a past decision)
- Survivorship bias / selection bias in data filtering
- Incorrect aggregation across timeframes
- Sign errors in P&L, position direction, fee application
- Calendar/holiday/half-day edge cases
- Floating-point in monetary math (should be Decimal or fixed-point)
- Idempotency violations in data writes
- Silent unit mismatches (cents vs dollars, ms vs s, basis points)

DO NOT REPORT: generic correctness already in Specialist 2's lane unless it touches the money path.

For each finding: describe the silent-failure mode and how the bug surfaces in production output.
```

### Specialist 4 — Data & Persistence

```
SPECIALTY: Database schema, migrations, ORM usage, data integrity, persistence patterns.

CHECK FOR:
- Migrations: irreversible operations, data-loss risk, missing indexes, lock-holding DDL on large tables
- Migration ordering / dependency mistakes
- Schema drift between models and migrations
- N+1 query patterns
- Missing transactions on multi-step writes
- Session/connection leaks (no context manager, no explicit close)
- Per-row commits in batch contexts (should batch)
- Raw SQL where ORM would be safer
- Missing FK constraints, missing NOT NULL on required fields
- Storing large blobs in OLTP store when an object store is appropriate
- Index missing on columns used in WHERE/ORDER BY of new queries
- Backfill scripts that don't chunk
- No rollback path for new persistence operations

PROJECT-AWARE: respect any persistence rules in CLAUDE.md (e.g., "no raw OHLC in Neon", "batch writes for sweeps", "session context managers required").

DO NOT REPORT: API contract issues (Specialist 5), test coverage (Specialist 7).
```

### Specialist 5 — API Contracts & Boundaries

```
SPECIALTY: API surfaces, request/response schemas, protocol contracts, versioning.

CHECK FOR:
- FastAPI/Flask/Express route definitions: status codes, error shapes, missing validation
- Pydantic / Zod / DTO schemas: missing fields, wrong types, no constraints on user-controlled strings
- OpenAPI / generated-client drift (e.g., schema changed but generated types not regenerated)
- WebSocket protocols: message-shape changes that break existing clients, missing close codes
- Breaking changes to public response shapes without versioning
- CORS, rate limits, auth requirements missing on new endpoints
- Inconsistent error envelope (some routes return {error:...}, others raise)
- Deprecated routes left undeprecated
- gRPC/proto changes: field renumbering, removed fields, type changes

DO NOT REPORT: implementation correctness inside route handlers (Specialist 2).
```

### Specialist 6 — Frontend & UX Integrity

```
SPECIALTY: Frontend code quality, type safety, accessibility, state management.

CHECK FOR:
- Type safety: any/unknown/non-null-assertions added, missing types on public components
- React: hook dependency errors, stale closures, key bugs in lists, mutating state directly, missing cleanup in effects
- Accessibility: missing alt, missing labels on form fields, insufficient color contrast claims, keyboard traps, missing focus management on modals
- Performance: unmemoized expensive renders, large bundles added, blocking main thread
- Build correctness: dynamic imports without code-splitting, broken Vite/webpack configs
- State management: prop drilling that should be context, context overused, race conditions in fetch
- CSS: Tailwind/CSS leaks, !important abuse, inline-style with security implications
- Routing: client-side navigation breaks, history mishandling

DO NOT REPORT: backend issues, generic correctness covered by Specialist 2 unless React-specific.
```

### Specialist 7 — Tests & Coverage

```
SPECIALTY: Test quality, coverage, mock fidelity, test-suite health.

CHECK FOR:
- New public functions/classes/routes/components without direct test coverage (TQ-01 blocking)
- Tests that mock the system-under-test (mocking your own code is a smell)
- Mocks that don't validate interface (use create_autospec for Python, vi.spyOn with type checks for TS)
- Tests that hit real external services (Polygon, Stripe, AWS) when they should be mocked
- Test names that describe implementation rather than behavior
- Brittle assertions (asserting on log strings, exact error messages, internal state)
- Tests with no assertions
- xfail/skip without expiry tag or linked issue
- Snapshot tests added without review
- Test files placed wrong (unit vs integration mix)
- Disabled tests without justification (ts: it.skip / py: @pytest.mark.skip without reason)

DO NOT REPORT: production code issues — only test code and coverage of production changes.

Use Phase 1 tests.txt artifact for failing tests; failing tests are CRITICAL.
```

### Specialist 8 — Architecture & Simplicity

```
SPECIALTY: Structural quality, scope containment, coupling, simplicity discipline.

CHECK FOR:
- MB-01 (BLOCKING): work outside the story/spec scope. Use story.md from bundle.
- MB-03 (BLOCKING): circular dependencies introduced (use imports.txt).
- SME-03: coordination and computation complected in one place when separable.
- Premature abstraction: new generic interface for one caller; speculative extension points.
- Functions exceeding ~50 lines; files exceeding ~400 lines; classes with too many responsibilities.
- Hidden state: module-level mutable globals, singletons that should be passed.
- Inappropriate intimacy across module boundaries.
- Boundary violations: UI imports from data layer, core imports from API layer, etc.
- Dead code added (unused exports, commented-out blocks).
- Backwards-compatibility shims added for callers that don't exist.

DO NOT REPORT: micro-style issues, single-line nitpicks. Architecture-level only.
```

### Specialist 9 — Documentation & Spec Consistency

```
SPECIALTY: Docs match shipped code, spec/story alignment, comment quality.

CHECK FOR:
- DOC-01 (BLOCKING): story acceptance criteria vs shipped behavior — mismatches.
- Public functions added without docstrings (Python) or JSDoc/TSDoc on exported types.
- Docstrings that contradict the code (param renamed but docstring not updated).
- README / CHANGELOG / ARCHITECTURE.md references to renamed/removed symbols.
- Comments that explain WHAT (redundant) instead of WHY.
- Stale TODO comments without owner or expiry.
- Configuration tables in docs out of sync with config schema.
- Migration descriptions that don't match the migration body.
- Story status not updated when work is complete (BMAD Definition-of-Done).

DO NOT REPORT: code quality issues. Docs/spec/comments only.
```

---

## Phase 3 — Chain-of-Verification (per finding)

For **every finding** emitted by Phase 2, spawn a verifier fork. Run verifiers in parallel batches (e.g., 8–10 per message).

Verifier prompt template:

```
ROLE: Independent verifier. You did NOT produce this finding.

INPUT FINDING:
[paste the finding object: file:line, severity, claim, evidence]

CONTEXT BUNDLE: /tmp/review-<sha>/

YOUR JOB:
1. Re-read the cited file:line and surrounding context.
2. Determine: VERIFIED | REFUTED | REFINED.
   - VERIFIED: claim is correct as stated.
   - REFUTED: claim is wrong, hallucinated, or based on misreading. Explain why.
   - REFINED: claim is partly right; provide the corrected version (severity may go up OR down).
3. If VERIFIED, separately ask: "Is this MORE severe than reported?" If yes, propose upgraded severity with reason.

OUTPUT (strict):
{
  "verdict": "VERIFIED" | "REFUTED" | "REFINED",
  "evidence": "<quoted lines + reasoning>",
  "severity_change": null | { "from": "...", "to": "...", "reason": "..." },
  "revised_finding": null | { ...full finding... }
}
```

Drop REFUTED findings. Replace originals with `revised_finding` where REFINED. Apply severity changes.

This catches LLM hallucinations and under-called severities. Pattern: Chain-of-Verification (Dhuliawala et al., 2023).

---

## Phase 4 — Red Team Pass

Spawn **one** independent fork that has **not seen any Phase 2 findings**.

```
ROLE: Adversarial red-team reviewer. Your specialists missed something. Find it.

CONTEXT: /tmp/review-<sha>/ — diff, full files, callers, imports, lints, tests, story, CLAUDE.md.

YOUR JOB: assume the prior review missed at least one important issue. Bias toward:
- Security vectors (auth bypass, injection, secret exposure, deserialization)
- Money-path silent failures (off-by-one in critical math, sign errors, look-ahead bias, idempotency violations)
- Multi-step operations with no completion tracking (partial-failure leaving inconsistent state)
- Cross-file invariant violations (imports.txt + callers.txt help)
- Story scope violations (compare diff to story.md acceptance criteria)

GROUNDING RULES are the same as specialists: file:line citation, no speculation, confidence prefixes.

OUTPUT: same Specialist Output Schema. Mark each finding with `source: "red-team"`.
```

Red-team findings go through Phase 3 verification just like specialist findings.

---

## Phase 5 — Synthesis & Judge

Run synthesis inline (the orchestrator) — do not fork. You need the verified findings list and full Phase 1 context.

### 5a. Deduplicate

Two findings are duplicates if they share **file:line range AND root cause description**. Merge:
- Take the higher severity
- Concatenate distinct evidence
- Increase confidence one tier if ≥2 specialists independently produced the finding (Possible→Likely, Likely→Definite)

### 5b. Cross-file pattern consolidation

If ≥3 files exhibit the same anti-pattern, collapse into one finding:
```
Pattern: <description>
Files: file1:lineA, file2:lineB, file3:lineC
```
This prevents the report from being dominated by repetition.

### 5c. Heuristic recalibration (deterministic)

Apply these post-LLM rules:

- **Diff mode only:** a finding pointing only at context (non-`+`) lines AND severity < CRITICAL → drop.
- **Path mode:** a finding citing a file outside `$TARGET_PATH` → drop.
- "Missing test" findings where Phase 1 tests.txt shows passing tests covering the symbol → drop.
- "Hardcoded value" findings where the value is in a constants module already → drop.
- "Possible null deref" where the call site is guarded by an upstream check shown in callers.txt → demote one tier or drop.
- Style findings (NIT) where the project uses a formatter (ruff format / prettier) and lint passed → drop.
- A failing lint or failing test from Phase 1 → ensure represented as ≥ HIGH (CRITICAL if test failure in changed code).

### 5d. Quality-gate scoring

Score = 100 − (CRITICAL × 30) − (HIGH × 15) − (MEDIUM × 5) − (NIT × 1).

Verdict logic:
- Any CRITICAL → REQUEST_CHANGES
- Score < 70 → REQUEST_CHANGES
- Lint failed → REQUEST_CHANGES
- Test failed → REQUEST_CHANGES
- **Diff mode only:** story scope violation (MB-01) → REQUEST_CHANGES
- Otherwise → APPROVE

If APPROVE but ≥1 HIGH remains, label "APPROVE WITH FOLLOW-UPS" and list them prominently.

In **path mode**, the verdict is informational ("REQUEST_CHANGES" means "this code has blocking-grade issues that should be fixed"); there is no merge gate to enforce. The score and findings list are the primary artifact.

---

## Phase 6 — Output

Output exactly this structure. Do not add prose preamble. Do not summarize the diff except in §1.

```markdown
## Code Review

**Mode**: diff | path
**Target**: <RANGE> or <PATH>  ·  **Files**: N  ·  **Lines**: +N / −N (diff) or N total (path)
**Verdict**: APPROVE | APPROVE WITH FOLLOW-UPS | REQUEST_CHANGES  ·  **Score**: NN/100
**Phase 1 gates**: lint=PASS|FAIL · type-check=PASS|FAIL · tests=PASS|FAIL · scope(MB-01)=PASS|FAIL|N/A

### 1. Summary
<2–4 sentence diff summary from Phase 1h>

### 2. Blocking Findings (CRITICAL)
For each:
- **`file:line`** · Definite|Likely|Possible · <one-line claim>
  - **Why it matters:** <impact>
  - **Evidence:** <quoted lines or artifact reference>
  - **Fix:**
    ```<lang>
    <concrete patch or guidance>
    ```

(or "None identified")

### 3. High-Priority Findings (HIGH)
[same format]

### 4. Medium-Priority Findings (MEDIUM)
[same format, fix may be terser]

### 5. Nits (NIT)
- `file:line` · <one-line claim> → <fix>

### 6. Quality Gates
| Gate | Status | Detail |
|---|---|---|
| MB-01 Scope containment | PASS / FAIL | |
| MB-03 No circular deps | PASS / FAIL | |
| TQ-01 Test coverage | PASS / FAIL | |
| DOC-01 Docs match code | PASS / FAIL | |
| EH-01 No silent error swallowing | PASS / FAIL | |
| Linters | PASS / FAIL | <command output excerpt if FAIL> |
| Test suite | PASS / FAIL | <failing test names> |

### 7. Per-File Appendix
<file path>
- <severity> `:line` <one-line claim>
- ...

(repeat per file with findings; omit files with no findings)

### 8. Process Notes
- Specialists run: 9
- Findings before verification: N  ·  refuted: N  ·  refined: N
- Red-team additions: N
- Duplicates merged: N
- Heuristic drops/demotions: N

### 9. Learnings Journal Candidates
If a repeatable failure pattern was detected, propose a one-paragraph entry for `bmad/wintermute-bmad/docs/learnings-journal.md` (or project equivalent). Otherwise: "None."
```

---

## Appendix A — Severity Rubric (3-Dimension)

Score each finding on three axes; the highest single axis sets severity.

| Axis | NIT | MEDIUM | HIGH | CRITICAL |
|---|---|---|---|---|
| **Risk / determinism** | Style only | Latent bug, narrow trigger | Likely bug, common path | Production-breaking, security, data loss |
| **Business / customer impact** | None | Annoyance | Lost trust / wrong output | Revenue / legal / safety |
| **Cost of being wrong** | Trivial to fix later | Tech-debt accrual | Hard to roll back | Irreversible / customer-visible incident |

For a financial system: any silent corruption of P&L, fills, or position state defaults to CRITICAL on the impact axis.

## Appendix B — Evidence Rules

1. Every finding cites `file:line` (or `file:line-range`) reachable from `/tmp/review-<sha>/`.
2. **Diff mode:**
   - CRITICAL findings may cite context (non-`+`) lines.
   - HIGH/MEDIUM/NIT must cite added or modified (`+`) lines only. If the issue is in a context line, either upgrade to CRITICAL with justification or drop.
3. **Path mode:**
   - All severities may cite any line within the target.
   - Findings outside the target path are out of scope; drop them.
4. "Missing X" findings must demonstrate X is missing — not just absent from the visible region. Read the file.
5. Verifier (Phase 3) may overrule based on full-file context.

## Appendix C — Confidence Prefixes

- **Definite:** clear bug or violation visible in cited evidence
- **Likely:** strong evidence; one verification step would confirm
- **Possible:** plausible concern, lower base rate, worth checking

Possible findings at NIT severity are dropped in Phase 5c by default.

## Appendix D — Specialist Output Schema

Each fork returns a JSON-ish list:

```json
[
  {
    "id": "<specialist>-<n>",
    "specialist": "Security|Correctness|Domain|Data|API|Frontend|Tests|Architecture|Docs",
    "file": "path/to/file.py",
    "line": 123,
    "line_range": [120, 128],
    "severity": "CRITICAL|HIGH|MEDIUM|NIT",
    "confidence": "Definite|Likely|Possible",
    "claim": "<one-line description>",
    "why": "<impact>",
    "evidence": "<quoted lines or artifact reference>",
    "fix": "<patch or guidance>",
    "tags": ["MB-01", "EH-01", ...]   // quality-gate IDs if applicable
  }
]
```

## Appendix E — Anti-Hallucination Checklist (final gate before output)

Before emitting Phase 6, verify:
- [ ] Every finding has `file:line` traceable to the diff or bundle
- [ ] No section was filled with invented findings to "look complete"
- [ ] "None identified" is used wherever appropriate
- [ ] Severities applied per Appendix A (3-dimension rubric)
- [ ] Phase 3 REFUTED findings are NOT in the output
- [ ] Phase 3 severity upgrades ARE applied
- [ ] Cross-file consolidation (Phase 5b) applied
- [ ] Quality-gate score arithmetic checked
- [ ] Verdict matches Phase 5d logic

---

## Project-Local Override

If `.claude/commands/max-review.md` exists in the project root, it shadows this file entirely. Project overrides should preserve this 6-phase structure and inject project-specific paths, lint/test commands, and code-style mandates into the relevant specialist prompts.

> **Note**: This is the deliberate, maximum-rigor review — invoke it on demand (`/max-review`) or at the end of an epic. The lightweight per-story review inside `/implement` (Phase 8) is inline and spawns no agents; it does **not** call this pipeline. See also the lightweight standalone `/review`.
