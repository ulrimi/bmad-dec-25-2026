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

Review `CLAUDE.md`, `AGENTS.md`, `ARCHITECTURE.md` and `bmad/config/core-config.yaml`. Run `/configure` or `$configure` to check project defaults. Verify the configured commands against the actual project before relying on them. `AGENTS.md` points Codex and OpenCode to the shared instructions. Existing instruction files are preserved.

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

For an existing `bmad/config/` project, preview missing additions with `init-bmad --upgrade --dry-run`, then select additions with `init-bmad --upgrade`. Re-initialization stops before overwriting the existing project. Legacy `bmad/qf-bmad/` projects retain their layout.

## Parallel Development with `claude-feature`

`claude-feature` creates isolated git worktrees so you can run multiple Claude Code sessions in parallel — each on its own branch, with its own working directory, sharing the same `.git` backend.

### Basic Usage

```bash
# Create a worktree and launch Claude Code
claude-feature my-feature
# -> Creates project-my-feature/ on feature/my-feature branch
# -> Symlinks .claude/, CLAUDE.md, AGENTS.md, bmad/, venv/ from main repo
# -> Launches Claude Code interactively

# Inside Claude Code:
> /implement my-feature
```

### Modes

```bash
# HITL (default) — interactive, with permission prompts
claude-feature my-feature

# Yolo — interactive, but skips permission prompts
claude-feature --yolo my-feature

# Ralph — fully autonomous, skips permissions
claude-feature --ralph my-feature
```

### Parallel Loops

Run multiple features simultaneously in separate terminals:

```bash
# Terminal 1
claude-feature frontend-redesign

# Terminal 2
claude-feature api-refactor

# Terminal 3
claude-feature --ralph test-coverage
```

Each terminal gets an isolated worktree with its own branch. Changes don't interfere with each other.

### Management

```bash
claude-feature --list              # Show all active worktrees
claude-feature --remove my-feature # Remove a specific worktree (with safety checks)
claude-feature --clean             # Remove all worktrees
```

### How It Works

1. Creates a git worktree at `../project-name/` (sibling to main repo)
2. Symlinks shared resources (`.claude/`, `CLAUDE.md`, `AGENTS.md`, `bmad/`, `venv/`) so Claude Code has full context
3. Sets environment variables (`CLAUDE_FEATURE`, `CLAUDE_WORKTREE`, `CLAUDE_MODE`)
4. Launches `claude` in the worktree directory
5. After work is done: review changes, push, create PR, merge as normal

### CLI Reference

```
claude-feature <name>              HITL worktree (feature/<name> branch)
claude-feature --yolo <name>       HITL worktree (skip permissions)
claude-feature --ralph <name>      Ralph worktree (ralph/<name> branch, autonomous)
claude-feature --list              List all active worktrees
claude-feature --remove <name>     Remove a specific worktree
claude-feature --clean             Remove all non-main worktrees
claude-feature --help              Show help
```

## Maintaining the harness

See [installation details](TEAM_GUIDE.md) and the [source inventory](docs/inventory.md). Run the offline installation tests with `python3 -m unittest discover -s tests -v`. To transfer a committed revision, build an archive that includes the hidden `.claude` directory.

```bash
git archive --format=tar.gz --prefix=bmad-framework/ -o ../bmad-framework.tar.gz HEAD
```

## License

MIT
