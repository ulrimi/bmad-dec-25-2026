---
name: story
description: Create, list, or implement a repository-local BMAD story. Use when the user invokes `$story` with an epic, story path, or `create epic/story` request.
---

# Story Creation & Implementation

Use the current Git root. Read the project's AGENTS.md and CLAUDE.md when present.
Resolve `bmad/config/` against the project. For older projects without that config,
use `bmad/qf-bmad/` when present. Follow its `core-config.yaml`,
`workflows/bmad-flow.md`, specialist routing and local exclusions over generic examples.
If `source.yaml` exists, use its template directory for missing shared files.

**Trigger**: `$story <epic-or-story>`

Work with story: **$ARGUMENTS**

This command handles both creating new stories and implementing existing ones.

## Intent Detection

Parse `$ARGUMENTS` to determine mode:

| Input Pattern | Mode | Action |
|---------------|------|--------|
| `epic-name/story-name` | Implement | Load and implement existing story |
| `create epic-name/story-name` | Create | Create new story in epic |
| `epic-name` only | List | Show stories in epic, ask which to work on |

---

## Step 0: Establish Repository Root (MANDATORY)

```bash
REPO_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
```

ALL `bmad/` paths below are relative to `$REPO_ROOT`. Never use bare `bmad/epics/`.

---

## Mode: Implement Existing Story

### Step 1: Load Story Context

```bash
# Find the story in THIS repo
cat "$REPO_ROOT/bmad/epics/[epic]/stories/[story].md"
```

### Step 2: Identify Specialist

Read `bmad/config/agents/bmad-master.md` and the configured specialist list.
Use the story's assigned specialist or match its domain to an existing file in
`agents/active/`. If none applies, follow the master's guidance.

### Step 3: Load Specialist Persona

Read the identified specialist file and adopt its:
- Expertise and principles
- Command patterns
- Quality criteria

### Step 4: Execute Implementation

Follow the story's:
- Acceptance criteria (implement each)
- Technical context (follow patterns)
- Testing requirements (write tests)

### Step 5: Update Story Status

After implementation:
```markdown
Status: ✅ Complete
**Completed**: [TODAY'S DATE]

## Completion Notes
- [What was implemented]
- [Files changed]
- [Tests added]
```

---

## Mode: Create New Story

### Step 1: Verify Epic Exists

```bash
ls "$REPO_ROOT/bmad/epics/" | grep -i [epic-name]
```

If epic doesn't exist, suggest using `$epic` first.

### Step 2: Gather Story Context

Deploy exploration:
```yaml
subagent_type: Explore
thoroughness: quick
prompt: |
  Quick exploration for story context: $ARGUMENTS

  Find:
  - Files that will be touched
  - Patterns to follow
  - Related existing code
```

### Step 3: Execute Create Story Task

Read and follow: `$REPO_ROOT/bmad/config/tasks/create-story.md`

Ensure story includes:
- Clear user story (As a/I want/So that)
- Testable acceptance criteria
- Technical context with real file paths
- Testing requirements
- Definition of done

### Step 4: Create Story File

Write to: `$REPO_ROOT/bmad/epics/[epic]/stories/story-00N-[name].md`

### Step 5: Update Epic Overview

Add story to epic's story list with status.

---

## Mode: List Stories

### Step 1: Show Epic Stories

```bash
ls "$REPO_ROOT/bmad/epics/[epic]/stories/"
```

### Step 2: Show Status Summary

```markdown
## Stories in [Epic]

| # | Story | Status | Specialist |
|---|-------|--------|------------|
| 001 | [name] | ⏳ In Progress | api-gateway |
| 002 | [name] | ✅ Complete | frontend |
| 003 | [name] | 📋 Ready | sqlalchemy |
```

### Step 3: Ask User

"Which story would you like to work on?"

---

## Quick Reference

```bash
# Implement existing story
$story data-cache/parquet-store

# Create new story
$story create billing/invoice-pdf

# List stories in epic
$story billing
```

Process: **$ARGUMENTS**
