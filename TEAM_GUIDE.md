# Installation and migration

## Where the files go

| Client | Installed files |
| --- | --- |
| Claude Code | Individual commands and phase directories in `~/.claude/commands/`, `~/.claude/skills/phased-deep-review/`, `~/.claude/CLAUDE.md`, `~/.claude/bmad-template/`, `~/.claude/scripts/{init-bmad,claude-feature}` and `~/.local/bin/claude-feature` |
| Codex | `~/.agents/skills/<name>/SKILL.md` with supporting files where needed, plus `~/.local/bin/codex-feature` |
| OpenCode | `~/.config/opencode/commands/<name>.md` invokes the corresponding skill. OpenCode alone uses `~/.config/opencode/skills/`. A joint install shares `~/.agents/skills/` with Codex. |
| Codex or OpenCode | `~/.local/bin/init-bmad` plus workflow sources, templates and the phased review runbook in `~/.local/share/bmad/` |
| Installer | Ownership records and any explicit conflict backups in `~/.local/state/bmad-framework/` |

These paths use the clients' standard home directories. See the [Claude Code command documentation](https://code.claude.com/docs/en/skills), [Codex skill discovery](https://developers.openai.com/codex/skills/), [OpenCode skills](https://opencode.ai/docs/skills/) and [OpenCode commands](https://opencode.ai/docs/commands/).

## Keep an existing environment intact

1. Check `type -a init-bmad claude-feature codex-feature` and `ls -ld ~/.claude/commands ~/.claude/bmad-template ~/.agents/skills ~/.codex/skills`. Save local edits, including untracked workflows. A symlink into a Git checkout changes when that checkout changes branches.
2. Try the new version with a disposable home first. Run these commands from the framework checkout.

```bash
scratch=$(mktemp -d)
HOME="$scratch" ./install.sh --all --copy
git init -q "$scratch/demo"
(cd "$scratch/demo" && HOME="$scratch" "$scratch/.local/bin/init-bmad" --non-interactive)
HOME="$scratch" ./uninstall.sh --dry-run
```

3. To migrate deliberately, preserve the old checkout. Move a legacy whole-directory commands link aside as a link, leaving its target intact. Retain any unrelated commands separately. Review existing global CLAUDE.md and overlapping skill names in both `~/.codex/skills` and `~/.agents/skills`. Avoid duplicate registrations of the same name. The installer leaves `~/.codex/skills` alone.
4. Run the chosen install command with `--dry-run` first. Unmanaged files or modified copies block the entire install. To replace them explicitly, `--force` moves conflicts to a unique backup directory before installing. It cannot write through a symlinked parent. Backups remain available after uninstall. Reconcile local customizations by hand.
5. Reopen the provider and check that `merge` and `max-review` appear in its command or skill picker. Do not invoke `merge` as a smoke test.

## Updating and uninstalling

Rerun the same install command after updating the checkout. In link mode source edits take effect immediately. Rerun installation to refresh generated wrappers or add commands. Copy mode is independent of the original checkout. When changing from OpenCode-only to combined discovery, uninstall the previous managed set first to avoid duplicate skill names.

`./uninstall.sh --dry-run` previews removal. `./uninstall.sh` removes matching managed files for **all installed providers**, keeping changed copies, unrelated files, shell startup files, backups and project directories. It leaves empty parent directories in place. It does not remove installations from older versions that lack ownership records.

## Updating templates and skills

- The top-level Markdown files in `.claude/commands/` define the available names. `implement/` and `configure/` are phase dependencies.
- `skills/<name>/` holds provider-specific Codex and OpenCode workflows, metadata and references. For equivalent workflows, `SHARED` in `install.py` generates a small skill pointing at the installed command. Each OpenCode slash command passes its arguments to the skill.
- Add new names to the test inventory and either supply a dedicated skill or add a shared description. Keep settings, personal paths, credentials and backup copies outside the repository.
- `init-bmad` renders `.claude/bmad-template/`. Projects own their copied files and epics. Global updates leave them untouched. If an existing AGENTS.md is present, incorporate the desired BMAD pointers into it explicitly.
