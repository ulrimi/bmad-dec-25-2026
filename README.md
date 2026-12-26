# BMAD Framework

Use one checkout to install 24 story-driven development workflows for Claude Code, Codex and OpenCode. Each project keeps its own epics, stories, specialists and validation commands.

## Install on a new machine

Use Bash, Git and Python 3.9 or newer. From the extracted archive or a checkout containing this installer, run

```bash
./install.sh --all --copy --dry-run
./install.sh --all --copy
export PATH="$HOME/.claude/scripts:$HOME/.local/bin:$PATH"
```

Add the export to your shell profile if needed. The installer leaves shell profiles alone. Restart your clients so they pick up the installed files. GitHub workflows require an authenticated `gh` CLI. Individual workflows can also call project tools such as Repomix.

| Goal | Command |
| --- | --- |
| All three providers, independent of the checkout | `./install.sh --all --copy` |
| All three providers, linked to your working tree | `./install.sh --all --link` |
| Claude Code only, linked as before | `./install.sh` |
| Codex and OpenCode | `./install.sh --providers codex,opencode --copy` |
| OpenCode only, with its own skills directory | `./install.sh --provider opencode --copy` |
| Codex only | `./install.sh --provider codex --copy` |
| Preview removal of all managed files | `./uninstall.sh --dry-run` |

**Existing installation?** Start with the [migration guide](TEAM_GUIDE.md). The installer checks for conflicts before writing. It stops at a symlinked parent directory, including a legacy `~/.claude/commands` link. Do not run an older uninstaller over a mixed installation.

## Start a project

```bash
cd /path/to/project
git init                       # only for a new Git repository
init-bmad                      # interactive
```

For unattended setup in a fresh project, use

```bash
init-bmad --non-interactive --stack typescript --specialists backend,frontend,qa
```

### First epic · `bmad-setup`

`init-bmad` creates `bmad/epics/bmad-setup/epic-overview.md` and one ready story, `stories/story-bs-001-adapt-bmad.md`. The first specialist you selected owns the story. To see the workflow in action and customize the harness, paste the command printed by `init-bmad` into your AI client at the repository root.

| Client | Command |
| --- | --- |
| Claude Code or OpenCode | `/implement bmad/epics/bmad-setup/stories/story-bs-001-adapt-bmad.md` |
| Codex | `$implement bmad/epics/bmad-setup/stories/story-bs-001-adapt-bmad.md` |

The story starts by inspecting repository instructions, source code, tests, build scripts and CI. It then adapts the active agents, routing, workflows, templates and checks under `bmad/config/`. It asks for a sample story walkthrough to verify the result. In reference mode, customizations stay in local overrides. Initialization itself only scaffolds the files.

Review `CLAUDE.md`, `AGENTS.md`, `ARCHITECTURE.md` and `bmad/config/core-config.yaml` before relying on generated commands. Existing instruction files are preserved. Use `/configure` or `$configure` to check for remaining gaps.

## Workflows

Use slash commands in Claude Code and OpenCode. Use the same names with a dollar sign in Codex. For example, start with `/epic add CSV export` or `$epic add CSV export`, refine the stories, then run `/implement csv-export` or `$implement csv-export`.

| Purpose | Names |
| --- | --- |
| Discovery and planning | `bmad`, `think`, `explore`, `plan`, `epic`, `refine`, `story` |
| Setup and development | `configure`, `dev`, `implement` |
| Quality | `review`, `max-review`, `phased-review`, `simplify`, `maintain`, `score` |
| Git and GitHub | `status`, `sync`, `push`, `pr`, `merge` |
| Worktree management | `ralph-feature`, `ralph-status`, `ralph-cleanup` |

**`merge`** commits outstanding work, pushes, creates or reuses a PR, waits for checks, merges the verified head and synchronizes the actual base branch. Invoke it only for that full operation.

**`max-review`** runs nine specialist perspectives, verification and a blind red team. Claude retains its standalone pipeline. Codex and OpenCode use the bundled report-only protocol in `skills/max-review/references/`. No external skills checkout is needed.

**`phased-review`** keeps the provider-specific behavior. Claude's command directs a serial fix pass after parallel review. Codex and OpenCode use the gated runbook with an optional `auto` mode. Posting review comments requires approval.

The provider-specific `implement` and `review` procedures also retain their distinct review depth. OpenCode follows the Codex skills. Ralph worktree preparation is available everywhere. Launching a Claude Ralph session still requires Claude Code and `claude-feature`.

## Project options

Run `init-bmad --help` in a Git repository for all options. The default copies shared workflow files into `bmad/config/`. Use `--full` for additional docs and lint starters. `--reference` instead records a path to this machine's templates, so avoid that option for projects you plan to move. `--gitignore` adds entries for BMAD and both instruction files. It leaves previously tracked files tracked.

For an existing `bmad/config/` project, preview missing additions with `init-bmad --upgrade --dry-run`, then select additions with `init-bmad --upgrade`. Upgrades offer the setup epic when it is absent and an active specialist is available. Existing setup directories, including unfinished work, are preserved. Re-initialization stops before overwriting the existing project. Legacy `bmad/qf-bmad/` projects retain their layout.

## Worktrees with `claude-feature` and `codex-feature`

Install both with `./install.sh --providers claude,codex --copy` or `./install.sh --all --copy`. Each provider also includes its launcher when installed alone. Put `~/.local/bin` on your PATH and install the corresponding provider CLI.

Run either command in a terminal from your main checkout after the first commit.

```bash
claude-feature --yolo test
# or
codex-feature --yolo test
```

For a repo named `project`, both open `../project-test/` on `feature/test`. The first launch creates the worktree. The next launch can resume it with either provider. Use different names for parallel edits.

**Use `--yolo` only in a trusted environment.** Claude receives `--dangerously-skip-permissions`. Codex receives `--dangerously-bypass-approvals-and-sandbox`. A Git worktree separates checked-out files but does not restrict access to your machine. Omit `--yolo` for normal provider settings.

```bash
claude-feature frontend-redesign
codex-feature api-refactor
claude-feature --ralph test-coverage
```

Claude sets `CLAUDE_FEATURE`, `CLAUDE_WORKTREE` and `CLAUDE_MODE`. It links missing local resources from the original checkout when available (`.claude/`, `CLAUDE.md`, `AGENTS.md`, `bmad/` and `venv/`). Changes through those links are shared. Claude's autonomous `--ralph` mode uses `ralph/<name>`, skips permissions and omits the BMAD link.

Codex sets `CODEX_FEATURE` and `CODEX_WORKTREE` and uses the files in the worktree. Commit any project instructions you want available in new Codex worktrees.

Both launchers support `--help`, `--list`, `--remove <name>` and `--clean`. Review `git worktree list` before cleanup. **`--clean` can forcibly remove other worktrees and uncommitted changes** after confirmation.

## Maintaining the harness

See [installation details](TEAM_GUIDE.md) and the [source inventory](docs/inventory.md). Run the offline installation tests with `python3 -m unittest discover -s tests -v`. To transfer a committed revision, build an archive that includes the hidden `.claude` directory.

```bash
git archive --format=tar.gz --prefix=bmad-framework/ -o ../bmad-framework.tar.gz HEAD
```

## License

MIT
