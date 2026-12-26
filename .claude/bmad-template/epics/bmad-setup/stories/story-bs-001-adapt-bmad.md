---
id: bmad-setup-001
epic: bmad-setup
specialist: "{{SETUP_SPECIALIST}}"
status: Ready
scope:
  - bmad/config/agents/active/
  - bmad/config/agents/bmad-master.md
  - bmad/config/core-config.yaml
  - bmad/config/workflows/
  - bmad/config/templates/
  - bmad/config/tasks/
  - bmad/config/checklists/
  - bmad/epics/bmad-setup/
depends_on: []
---

# Story: Adapt BMAD to {{PROJECT_NAME}}

**Story ID**: bmad-setup-001
**Epic**: bmad-setup
**Status**: Ready
**Assigned to**: {{SETUP_SPECIALIST}}
**Created**: {{SETUP_DATE}}
**Priority**: High

## User Story

As a maintainer, I want BMAD to route work to specialists who understand this
repository and give them the same instructions and checks that contributors use.

## Repository reconnaissance

Start at the Git root of the repository containing this story. **Inspect before
editing.** Read applicable AGENTS.md and CLAUDE.md instructions, the README,
architecture docs and contribution guidelines. Inspect the source layout,
representative code and tests, manifests, lockfiles, build scripts and CI.
Treat generated defaults as assumptions until confirmed.

Map domains to real paths, entry points, ownership boundaries and testing
patterns. Identify the working directory, prerequisites and exact commands for
each supported check. Record evidence and unresolved questions in the epic
overview before changing configuration. For an empty or sparse repo, keep
uncertain settings provisional and ask for missing decisions. Never invent
commands, paths or domains.

## Implementation Guidance

Work only in this project's BMAD files. Preserve existing customizations,
exclusions and required reviews. If `bmad/config/source.yaml` references shared
files, read them as needed and write project-specific overrides at the matching
paths under `bmad/config/`. Never edit the shared installation or a symlink
target outside the repository.

1. Tailor the specialists under `bmad/config/agents/active/` to the observed
   domains. Give each one concrete responsibilities, examples, file paths and
   quality checks. Add missing roles where justified. Reconcile routing in
   `agents/bmad-master.md` and the specialist list in `core-config.yaml`.
   Keep existing story assignments resolvable.
2. Adapt `bmad/config/workflows/`, including `bmad-flow.md` and the handoff
   from planning to implementation. Align setup, test, lint, format and runtime
   checks with the project's tooling and CI. Keep `core-config.yaml`, tasks and
   checklists consistent. Document any unavailable checks and why.
3. Adapt `bmad/config/templates/epic-template.md` and `story-template.yaml`
   to capture the relevant paths, specialist, dependencies, acceptance criteria
   and validation steps. Preserve reusable template variables, routing
   frontmatter and the epic and story file conventions.

## Acceptance Criteria

- [ ] Each changed role, workflow and template is justified by repository evidence or an explicitly recorded decision.
- [ ] The master agent and core configuration agree on active specialists. Every referenced specialist file exists.
- [ ] An example change in a real project area can be planned with the templates, routed to a specialist and checked using the documented workflow.
- [ ] The diff preserves project-specific requirements and stays within the intended local BMAD scope.

## Testing Requirements

Parse changed YAML and check referenced paths. Walk an example change through
the epic and story templates in memory without creating a second story. Verify
the resulting story metadata and specialist routing. Run applicable non-destructive
checks from their documented directories. Record commands, results, blockers
and any checks skipped with reasons.

## Definition of Done

Review the diff against the acceptance criteria. Update this story's status and
the epic's progress, decisions and outcomes when verification is complete.
