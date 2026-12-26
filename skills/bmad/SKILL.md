---
name: bmad
description: Create a high-compute BMAD epic and story plan using the user's established repository-local `bmad/` workflow. Use when the user invokes `$bmad` or asks for maximum-rigor discovery, decomposition, and epic planning of a novel or cross-cutting initiative.
---

# BMAD Maximum-Compute Protocol

Use the current Git root. Read the project's AGENTS.md and CLAUDE.md when present.
Resolve `bmad/config/` against the project. For older projects without that config,
use `bmad/qf-bmad/` when present. Follow its `core-config.yaml`,
`workflows/bmad-flow.md`, specialist routing and local exclusions over generic examples.
If `source.yaml` exists, use its template directory for missing shared files.

Use `$bmad <initiative>` to activate full discovery and decomposition for the initiative.

## Immediate Action

Execute the following protocol:

1. Establish the repository root and confirm `bmad/` exists or identify the project’s equivalent planning location.
2. Gather independent evidence on the current codebase, architecture, user/domain constraints, relevant tests, and risks. Parallelize only read-only, disjoint exploration.
3. Synthesize a problem statement, non-goals, dependencies, success measures, and implementation seams. Resolve contradictions against source code before planning.
4. Use the repository’s `bmad/config/tasks/create-epic.md` and `refine-epic.md` when present; otherwise create an equivalent epic overview and independently testable stories in the established `bmad/epics/` layout.
5. Give every story testable acceptance criteria, real touched-file context, dependencies, validation requirements, and an appropriate specialist/domain label.
6. Validate that stories cover the requested outcome without duplicate ownership, missing integration work, or circular dependencies.

## Execution

Do not begin implementation as part of this planning workflow unless the user also asks for it. Make only the planning artifacts needed for the new epic.

## Expected Outputs

After completion, you will have:
- `$REPO_ROOT/bmad/epics/[epic-name]/epic-overview.md` - Complete epic definition
- `$REPO_ROOT/bmad/epics/[epic-name]/stories/*.md` - Individual story files

**Note**: `REPO_ROOT` = `git rev-parse --show-toplevel`. All bmad/ paths are relative to the current repo root.
- Specialist assignments for each story
- Dependency graph and execution order
- Risk mitigations documented

## Quick Reference

```bash
# Full protocol for new initiative
$bmad webhook reliability improvements

# Full protocol for feature
$bmad add team collaboration features

# Full protocol for refactor
$bmad migrate to async task queue
```

Begin Phase 0 with the supplied initiative.
