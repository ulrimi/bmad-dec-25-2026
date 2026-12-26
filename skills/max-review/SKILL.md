---
name: max-review
description: Maximum-rigor code review with nine specialist lenses, independent verification, and a blind red team. Use for $max-review or an explicit deep review of a diff, PR, branch, working tree, file, or directory. Returns a findings report without auto-fixing; use $review for an ordinary review.
---

# Max Review — Codex adapter

Run the shared BMAD review workflow and **stop after returning the review findings report**. Review code, tests, documentation, and nits without editing them. Do not enter a fix pass, create commits, push, or post review comments as part of this skill. A later explicit request to implement findings is a separate task.

## Shared specification

Read [the shared protocol](references/protocol.md) and [evidence and reporting rules](references/findings.md) before starting. At panel setup read [the nine specialist checklists](references/specialists.md). Use the bundled references relative to this skill. Report any missing file before proceeding.

Accept `$max-review <base>...<head>`, `$max-review PR #123`, a branch/ref, a file/directory, `--diff`, `--path`, `--working-tree`, `--staged`, or no argument. Resolve and pin scope using Phase 0; do not interpret the feature branch's tracking upstream as its base.

## Codex orchestration

- This skill explicitly requests subagents. Spawn a bounded independent agent for every applicable specialist category, independent verifiers for candidates, and a fresh blind red-team agent. Read-only specialist investigations may overlap in files. Batch within available slots; do not omit categories to fit concurrency.
- Use available native agent tools (`spawn_agent`, messaging, follow-up, and waits or their equivalents). Wait for all assigned results before synthesis. Disclose delegation limits according to the shared protocol.
- Use a fresh context (`fork_turns="none"` when supported) and pass scope, snapshot paths, relevant instructions, checklist, and schema explicitly. Do not send prior candidates or the implementation conversation to investigators or the red team. Verifiers receive only their assigned candidates and relevant raw context; small related batches still require an individual verdict per ID. Inherit the configured model/effort unless the user explicitly requests another setting.
- Keep context inputs and result outputs separate in a unique temporary directory. Give the red team only input paths. All agents preserve the reviewed tree; reproduction files and check outputs stay in the temporary workspace.
- Track phase completion, category coverage, and candidate dispositions using available task tooling or temporary records. Report actual activity rather than assumed agent counts.

Run Phases 0–6, return the full report with distinct verified defects, unresolved risks, and suggestions, then end the task. Do not import Claude's post-report auto-fix instructions. When maintaining this skill, follow [the evaluation procedure](references/evaluation.md).
