# BMAD inventory and consolidation

Snapshot taken 2026-12-25. Git revisions identify the harness more reliably than a project's `bmad.version`. No release tags were advertised by the four GitHub remotes.

| Repository | Revisions inspected | Role |
| --- | --- | --- |
| [bmad-framework](https://github.com/ulrimi/bmad-framework) | `main` at `2190e25` and `framework/review-redesign` at `6a99129` | Consolidation target. Main has the current scaffold, upgrades and phase dispatch. Review redesign supplies the live commands. All other advertised feature branches were already ancestors of main. |
| [original-bmad](https://github.com/ulrimi/original-bmad) | `main` at `ba6ce3e`, `bmad-qfNotary` at `dc92bc9`, local `0b5e36e` | Universal Base 1.0.0 and early specialization. Preserve for history. |
| [bmad-max-review-skills](https://github.com/ulrimi/bmad-max-review-skills) | `main` at `1f25ddb` | Two earlier skills. Installed BMAD matches this snapshot. Installed max-review has newer instructions, metadata and four supporting references. |
| [bmadtemplate](https://github.com/ulrimi/bmadtemplate) | No heads or tags | Empty remote. |

## Installed sources

- The original local framework checkout was on `framework/review-redesign`. Local `main` was at `601acc3`. The global Claude commands, templates, instructions and both scripts used links into that checkout. Its untracked `merge.md` was included separately.
- The shell also had standalone `claude-feature` and `codex-feature` launchers in `~/.local/bin`. The harness uses the framework's Claude variant with `AGENTS.md` support and the standalone Codex launcher. Both verify the worktree before resuming it.
- Eighteen matching Codex skills were in `~/.agents/skills`. `merge` and `phased-review` came from `~/.codex/skills`. Its `max-review` entry linked back to `~/.agents/skills`. Four additional names came from Claude commands only, `configure`, `maintain`, `plan` and `score`.
- No dedicated OpenCode command or skill directory was present. The new installer supplies slash commands and uses the same skills as Codex.

## Project layouts

A bounded search through the home directory, excluding dependency trees, caches and system directories, found these project copies. Counts include worktrees and do not represent unique repositories.

| Directory | Count | Recorded project config versions |
| --- | ---: | --- |
| `bmad/config/` | 85 | 84 at 1.0.0, one missing core-config.yaml |
| `bmad/qf-bmad/` | 55 | 16 at 1.0.0, 28 at 1.1.0, one customized 2.0.0 variant, nine without a recognized version, one missing core-config.yaml |
| `bmad/wintermute-bmad/` | 27 | Additional docs and templates, no standalone core-config.yaml |

## Changes carried forward

The project used for comparison had a working refinement task, a project workflow in place of an absent global skill, specialist routing from its master file, project-defined validation commands, scope exclusions and extra review requirements. The templates and provider entry points carry forward these conventions. Product-specific services, vendor paths, review policies and test scripts remain in their projects.
