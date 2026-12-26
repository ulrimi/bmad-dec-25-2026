---
name: implement
description: Implement one or more repository-local BMAD stories through the established story-driven workflow. Use when the user invokes `$implement` with an epic, story shorthand, or epic/story file path.
---

# Implement Command - Story-Driven Development Execution

**Trigger**: `$implement <epic-or-story>`

Execute full implementation for: **$ARGUMENTS**

This command implements stories until completion. It handles epics (all stories), single stories, or multiple stories passed as arguments.

---

## Step 0: Establish Repository Root (MANDATORY — RUN FIRST, NO EXCEPTIONS)

**YOU MUST RUN THIS BASH COMMAND BEFORE ANYTHING ELSE. Do not search, glob, or read any files until this command has been executed and you have verified the output.**

```bash
# === MANDATORY STEP 0: Run this FIRST ===
REPO_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd) && \
echo "=== REPO_ROOT: $REPO_ROOT ===" && \
echo "=== Branch: $(git branch --show-current) ===" && \
echo "=== Worktree: $(if [ "$(git rev-parse --git-common-dir 2>/dev/null)" != "$(git rev-parse --git-dir 2>/dev/null)" ]; then echo "YES"; else echo "NO (main repo)"; fi) ===" && \
echo "=== Available epics ===" && \
ls "$REPO_ROOT/bmad/epics/" 2>/dev/null || echo "ERROR: No bmad/epics/ directory at $REPO_ROOT"
```

Use the current Git root. Read the project's AGENTS.md and CLAUDE.md when present.
Resolve `bmad/config/` against the project. For older projects without that config,
use `bmad/qf-bmad/` when present. Follow its `core-config.yaml`,
`workflows/bmad-flow.md`, specialist routing and local exclusions over generic examples.
If `source.yaml` exists, use its template directory for missing shared files.

**After running, verify:**
1. `REPO_ROOT` points to the correct repository (not a different project)
2. The epic from `$ARGUMENTS` appears in the "Available epics" list
3. If the epic is NOT listed, tell the user immediately — do NOT search elsewhere

**All subsequent paths use `$REPO_ROOT` as prefix:**
- Epic paths: `$REPO_ROOT/bmad/epics/[epic-name]/`
- Story paths: `$REPO_ROOT/bmad/epics/[epic-name]/stories/`
- Source paths: `$REPO_ROOT/src/`, `$REPO_ROOT/tests/`, etc.
- Specialists: `$REPO_ROOT/bmad/config/agents/active/`

**If in main repo (not worktree) and implementing a full epic**, warn:
```
Warning: You're in the main repository, not an isolated worktree.
Consider: `$ralph-feature $EPIC_NAME` first, then `$implement $EPIC_NAME`
Continue in main repo? [Y/n]
```

---

## Argument Parsing

Parse `$ARGUMENTS` to determine work scope. Resolution is tried **in order** — first match wins.

### Resolution Order (CRITICAL — follow this exact sequence)

For each argument, try these checks in order:

**Check 1: Direct file path to epic-overview.md**
- If arg ends with `epic-overview.md` and the file exists → **Epic Mode**
- Example: `bmad/epics/data-layer/epic-overview.md`

**Check 2: Direct directory path to an epic**
- If arg is a directory path AND it contains `epic-overview.md` → **Epic Mode**
- Use Glob to check: `$REPO_ROOT/{arg}/epic-overview.md`
- Examples: `bmad/epics/data-layer`, `bmad/epics/project-scaffold`
- This handles both relative and absolute paths

**Check 3: Direct file path to a story**
- If arg ends with `.md` and the file exists at `$REPO_ROOT/{arg}` → **Story Mode**
- Example: `bmad/epics/data-layer/stories/story-dl-001-exchange-calendar.md`

**Check 4: Epic name shorthand (no slashes or single segment)**
- If arg has no `/` → search for epic directory matching the name
- Use Glob: `$REPO_ROOT/bmad/epics/{arg}/epic-overview.md`
- If exactly one match → **Epic Mode** using that directory
- If no match → error with list of available epics from `$REPO_ROOT/bmad/epics/`
- Example: `data-layer` → finds `$REPO_ROOT/bmad/epics/data-layer/`

**Check 5: Epic/story shorthand (one slash)**
- If arg has exactly one `/` → split into `{epic-part}/{story-part}`
- Search: `$REPO_ROOT/bmad/epics/{epic-part}/stories/*{story-part}*.md`
- If exactly one match → **Story Mode**
- If multiple matches → show matches and ask user to pick
- If no match → error with available stories in that epic
- Example: `data-layer/parquet-store` → finds `story-dl-002-parquet-store.md`

**Check 6: Multiple story files**
- If multiple args each ending in `.md` → **Multi-Story Mode**
- Resolve each story file and queue in order given

**If none match**: Show error with the argument that failed and list available epics:
```bash
# List what's actually in this repo
ls "$REPO_ROOT/bmad/epics/"
```
```
Epic not found: [arg]

Available epics in $REPO_ROOT/bmad/epics/:
  - [list actual directories found]

Usage: `$implement <epic-name>` or `$implement <path/to/epic-or-story>`
```

### Step 1: Build the Story Queue

```python
# Pseudocode for queue building
story_queue = []

for arg in ARGUMENTS:
    epic_dir = resolve_epic_or_story(arg)  # Uses resolution order above

    if mode == EPIC_MODE:
        # Queue all incomplete stories from epic directory
        stories = glob(f"{epic_dir}/stories/story-*.md")
        for story in sorted(stories):
            if story.status not in ['Complete', 'Archived']:
                story_queue.append(story)
    elif mode == STORY_MODE:
        # Queue the specific story
        story_queue.append(resolved_story_path)

# Validate queue
if not story_queue:
    error("No incomplete stories found")
```

### Step 2: Display Work Plan

Before starting, show the user what will be implemented:

```markdown
## Implementation Queue

| # | Story | Status | Specialist |
|---|-------|--------|------------|
| 1 | story-001-parquet-cache.md | Ready | data-pipeline-specialist |
| 2 | story-002-strategy-refactor.md | Ready | strategy-engine-specialist |
| 3 | story-003-ui-updates.md | Blocked (needs 001, 002) | streamlit-ui-specialist |

**Estimated scope**: 3 stories, ~X files
**Branch**: feature/[epic-name]

Proceed with implementation? [Y/n]
```

---

## Story Implementation Protocol

For EACH story in the queue, execute this complete cycle:

### Phase Overview

| Phase | Name | Mandatory | Description |
|-------|------|-----------|-------------|
| 1 | Context Loading | ✅ | Read story, verify prerequisites, load specialist |
| 2 | Exploration | ✅ | Scan codebase, identify change scope |
| 3 | Implementation Planning | ✅ | Sequence changes, get user approval |
| 4 | Implementation Execution | ✅ | Write code file by file with todo tracking |
| 5 | Testing | ✅ | Run existing tests, write new tests |
| 6 | Validation & Linting | ✅ | Lint, type check, verify acceptance criteria |
| **7** | **Code Simplification** | **✅ MANDATORY** | **Review for over-engineering, apply Boy Scout Rule** |
| 8 | Commit | ✅ | Stage, commit with gate check for Phase 7 |
| 9 | Story Completion | ✅ | Update story file with completion notes |
| **10** | **Completion Summary** | **✅ AUTO** | **Display summary after ALL stories complete. Commits stay local — no push, no PR. User runs `$pr` when ready.** |

---

### Phase 1: Context Loading (2 min)

```yaml
1.1 Read Story File:
    - Load full story content
    - Extract: Goal, Acceptance Criteria, Technical Context, Testing Requirements
    - Identify: Touched files, dependencies, blocked-by stories

1.2 Verify Prerequisites:
    - Check if blocked-by stories are complete
    - If blocked: skip and move to next story, or ask user

1.3 Load Specialist Persona:
    - Match story domain to specialist file
    - Read specialist .md and adopt expertise

    - Use agents/bmad-master.md for routing and only configured specialists.
```

### Phase 2: Exploration (3-5 min)

```yaml
2.1 Quick Codebase Scan:
    subagent_type: Explore
    thoroughness: quick
    prompt: |
      Exploration for implementing: [STORY TITLE]

      Files mentioned in story: [LIST FROM TECHNICAL CONTEXT]

      Find:
      1. Current state of each file to be modified
      2. Patterns used in similar existing code
      3. Related tests that exist
      4. Import dependencies

      Output: File inventory with current line counts and key functions

2.2 Identify Change Scope:
    - List files to CREATE (new)
    - List files to MODIFY (existing)
    - List files to DELETE (if any)
    - List tests to CREATE or MODIFY
```

### Phase 3: Implementation Planning (2 min)

```yaml
3.1 Sequence Changes:
    Create ordered list of changes with rationale:

    1. [file1.py] - Add model class (foundation for others)
    2. [file2.py] - Add service functions (uses model)
    3. [file3.py] - Add router endpoints (uses service)
    4. [test_file.py] - Add tests (validates all above)

3.2 Show User the Plan:
    "I will make these changes in order:
     1. Modify data_layer.py - Add Parquet cache layer
     2. Modify strategy_engine.py - Refactor opening range logic
     3. Modify pnl_calculator.py - Add equity curve calculation
     4. Create tests/test_cache.py - 5 test cases

     Proceed? [Y/n/modify]"
```

### Phase 4: Implementation Execution

**CRITICAL**: Use TodoWrite to track each file. Mark complete as you go.

```yaml
4.1 For Each File in Sequence:

    a) Pre-Implementation:
       - Read current file (if modifying)
       - Identify exact insertion points
       - Review patterns to follow

    b) Write Code:
       - Follow specialist patterns
       - Follow CLAUDE.md style mandates:
         * Python: X | None syntax, Google docstrings
         * TypeScript: strict mode, functional components
       - Keep changes minimal and focused
       - Include error handling
       - Add logging where appropriate

    c) Post-Implementation:
       - Verify file is syntactically valid
       - Check imports are correct
       - Mark todo item complete

4.2 Implementation Rules:
    - ONE file at a time (no parallel file edits)
    - Commit logical units (not every file)
    - If stuck > 5 min on a file, ask user for guidance
    - Never leave files in broken state
```

### Phase 5: Testing

1. Read `commands.test` in the project's core-config.yaml. Follow any project
   overrides in AGENTS.md or CLAUDE.md. Use the documented test runner.
2. Run the suite and record the exit status. After a timeout, use `commands.test_fast`
   or a targeted subset to diagnose problems. A partial run cannot prove a full pass.
3. Add tests for the story's acceptance criteria and failure paths. Run new tests,
   any required coverage checks and the full configured gate before completion.
4. Fix failures. After three unsuccessful attempts, report the failing command and
   error and ask how to proceed. Report pre-existing failures separately.

### Phase 6: Validation & Linting

```yaml
6.1 Run commands.lint and commands.format_check from core-config.yaml.
    Respect project overrides and use commands.format_fix only within scope.
    Run structural_validation.checks when enabled.

6.2 Acceptance Criteria Verification:
    Go through EACH acceptance criterion in the story:

    - [ ] AC1: [description] - VERIFIED by [how]
    - [ ] AC2: [description] - VERIFIED by [how]
    - [ ] AC3: [description] - VERIFIED by [how]

    If ANY AC is not met: implement missing functionality
```

### Phase 7: Code Simplification (MANDATORY)

**Purpose**: Apply the Boy Scout Rule - leave code cleaner than you found it.

> **CRITICAL**: This phase runs on EVERY implementation. It is NOT optional.
> Only skip if user explicitly passes `--no-simplify` flag.

```yaml
7.1 Complexity Scan:
    Use sequential thinking to review ALL changes made in this story:

    mcp__sequential-thinking__sequentialthinking:
      thought: |
        MANDATORY SIMPLIFICATION REVIEW

        Files changed in this implementation: [LIST ALL FILES]

        Checking against CLAUDE.md simplification rules:
        1. SINGLE-USE ABSTRACTIONS: Are there helpers/utilities used only once?
        2. PREMATURE ABSTRACTIONS: Anything abstracted before 3 uses?
        3. LONG FUNCTIONS: Any functions >50 lines?
        4. DEAD CODE: Unused imports, variables, or commented code?
        5. OVER-HANDLING: Error handling for impossible scenarios?
        6. BACKWARDS-COMPAT HACKS: Unused _vars, re-exports, "# removed" comments?
        7. OBVIOUS COMMENTS: Comments explaining self-evident code?
        8. FEATURE CREEP: Configurability beyond what was asked?

        For each file, analyze systematically...
      totalThoughts: 6
      nextThoughtNeeded: true

7.2 Report Findings:
    ALWAYS produce a simplification report, even if empty:

    ## Simplification Analysis

    **Files reviewed**: [N]
    **Issues found**: [M]

    If M == 0:
      "✅ No simplification opportunities found. Code is clean."

    If M > 0:
      | # | File:Line | Issue | Severity | Action |
      |---|-----------|-------|----------|--------|
      | 1 | service.py:45 | Single-use helper | MEDIUM | Inline |
      | 2 | router.py:23-89 | 66-line function | HIGH | Split into 2 |
      | 3 | models.py:12 | Unused import | LOW | Remove |

      Apply simplifications? [Y/n/select]

7.3 Apply Approved Simplifications:
    For each approved simplification:

    TodoWrite:
      - content: "Simplify [file]: [issue]"
        status: in_progress

    a) Read current file state
    b) Apply the specific change
    c) Verify syntax is valid (python -m py_compile / tsc --noEmit)
    d) Mark todo complete

7.4 Re-Validate After Simplification:
    MUST re-run validation after ANY simplification changes:

    Repeat the configured test, lint and format checks from phases 5 and 6.

    If failures:
      - Identify which simplification broke things
      - Revert that specific change
      - Continue with remaining changes
      - Proceed to commit

7.5 Log Simplification Outcome:
    Record in story completion notes:

    ### Simplification Results
    - Files reviewed: [N]
    - Issues found: [M]
    - Issues fixed: [X]
    - Lines removed: [Y]
```

**IMPORTANT**: Never skip this phase silently. If skipping due to `--no-simplify`, explicitly log: "Simplification skipped per --no-simplify flag."

Before committing, complete all project-required reviews, including `workflows/privacy-review.md` when specified.

### Phase 8: Commit

```yaml
8.0 GATE CHECK - Verify Phase 7 Was Run:
    BEFORE committing, verify simplification phase completed:

    Phase 7 (Simplification) evidence (at least one):
    - Simplification report was output (even if "0 issues found")
    - Sequential thinking tool was invoked for complexity scan
    - Explicit "Simplification skipped per --no-simplify flag" log

    If missing: STOP and run Phase 7 before proceeding.

8.1 Stage Changes:
    ```bash
    git add [specific files changed]
    ```

8.2 Create Story-Scoped Commit:
    ```bash
    git commit -m "$(cat <<'EOF'
    feat(epic-name): Implement story-001 - [brief description]

    - [Key change 1]
    - [Key change 2]
    - [Key change 3]

    Story: bmad/epics/[epic]/stories/story-001-*.md

    EOF
    )"
    ```

8.3 Verify Commit:
    ```bash
    git log -1 --oneline
    git status  # Should be clean
    ```
```

### Phase 9: Story Completion

```yaml
9.1 Update Story File:
    Edit the story .md file:

    - Change Status: `📋 Ready` → `✅ Complete`
    - Add: `**Completed**: [TODAY'S DATE]`
    - Mark Definition of Done checkboxes: `[x]`
    - Add Completion Notes section:

    ```markdown
    ## Completion Notes

    **Implemented**: [DATE]
    **Commit**: [COMMIT HASH]

    ### Files Changed
    - `path/to/file1.py` - [what changed]
    - `path/to/file2.py` - [what changed]

    ### Tests Added
    - `tests/test_feature.py` - [N] test cases

    ### Simplification Results (REQUIRED)
    - Files reviewed: [N]
    - Issues found: [M]
    - Issues fixed: [X]
    - Lines removed: [Y]
    - Status: [Completed | Skipped (--no-simplify) | No issues found]

    ### Notes
    - [Any implementation decisions or deviations]
    ```

9.2 Update Epic Overview:
    If epic has a status table, update the story's row to Complete
```

---

## Queue Continuation

After completing a story:

```yaml
1. Check if more stories in queue
2. If yes:
   - Display: "✅ Story 001 complete. Next: Story 002 - [title]"
   - Check if next story was blocked on the one just completed
   - If unblocked: proceed automatically
   - If still blocked: skip and continue
3. If no more stories:
   - Proceed to Phase 10: Completion Summary (automatic)
   - Commits stay local. Do NOT push or open a PR. Tell user to run `$pr` when ready.
```

---

## Completion Summary (No Auto-Push, No Auto-PR)

**IMPORTANT**: `$implement` commits locally and stops. It never pushes and never opens a PR.
The user holds commits across multiple `$implement` runs (often a whole epic) and reviews the
combined diff later via the `$pr` command, on their own schedule. Do not push or run `gh pr create`
from this skill under any circumstance — not even if a `--push` or `--pr` flag is passed.

```yaml
Phase 10.1 - Display Implementation Summary:

    ## Implementation Complete

    ### Stories Implemented
    | Story | Status | Commit |
    |-------|--------|--------|
    | story-001-db-models | ✅ Complete | abc123 |
    | story-002-api-endpoints | ✅ Complete | def456 |

    ### Stories Skipped (if any)
    | Story | Reason |
    |-------|--------|
    | story-003-frontend | Blocked by external dependency |

    ### Branch Summary
    CURRENT_BRANCH=$(git branch --show-current)
    git log --oneline @{u}..HEAD 2>/dev/null || git log --oneline HEAD

Phase 10.2 - Report Final Result:

    ## Ready for Review

    | Property | Value |
    |----------|-------|
    | **Branch** | $CURRENT_BRANCH |
    | **Stories** | [N] implemented |
    | **Commits** | [count] (local only — not pushed) |

    Commits are local. Run `$pr` when ready to push and open a PR.
```

---

## Error Handling

### If Tests Fail
```
1. Attempt auto-fix (up to 3 attempts)
2. If still failing:
   - Show failure details
   - Ask: "Tests failing. Options: [R]etry, [S]kip story, [A]sk for help, [Q]uit"
```

### If Blocked Story
```
1. Check what it's blocked by
2. If blocker is in queue: reorder queue
3. If blocker is external: skip and note in summary
```

### If Implementation Unclear
```
1. Re-read story acceptance criteria
2. Check technical context for patterns
3. If still unclear: Ask user for clarification
4. Never guess on business logic
```

---

## Examples

```bash
# Implement entire epic (direct path to overview file)
$implement bmad/epics/data-layer/epic-overview.md

# Implement entire epic (direct path to directory — auto-finds epic-overview.md)
$implement bmad/epics/data-layer

# Implement entire epic (shorthand name — searches bmad/epics/)
$implement data-layer

# Implement single story (direct path)
$implement bmad/epics/data-layer/stories/story-dl-001-exchange-calendar.md

# Implement single story (shorthand: epic-name/story-keyword)
$implement data-layer/exchange-calendar

# Implement multiple specific stories
$implement story-dl-001-exchange-calendar.md story-dl-002-parquet-store.md
```

---

## Integration with claude-feature

When launched via `claude-feature <name>`:

1. Script creates worktree and starts Claude
2. Claude detects worktree name from CWD
3. Auto-suggests: "Detected worktree 'backtester-data-cache'. Run `$implement data-cache`?"
4. User confirms, implementation begins

---

Begin implementation of: **$ARGUMENTS**
