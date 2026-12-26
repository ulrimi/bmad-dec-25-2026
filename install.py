"""Manage just the files installed by this checkout. No provider CLI required."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CLAUDE = ROOT / ".claude"
HOME = Path.home()
STATE = HOME / ".local/state/bmad-framework"
MANIFEST = STATE / "install.json"
PROVIDERS = {"claude", "codex", "opencode"}

# These workflows have the same body across providers. Keep one copy in git.
SHARED = {
    "configure": "Detect project settings and fill BMAD configuration gaps",
    "dev": "Control the project's local development environment",
    "maintain": "Check project quality, consistency and documentation",
    "plan": "Create a BMAD execution plan",
    "pr": "Open a pull request for the current branch",
    "push": "Push the current branch",
    "ralph-cleanup": "Clean up a Ralph worktree",
    "ralph-feature": "Prepare an isolated Ralph worktree",
    "ralph-status": "Show Ralph worktree status",
    "score": "Evaluate and record per-domain quality scores",
    "simplify": "Review and simplify code",
    "status": "Report repository and branch status",
    "sync": "Synchronize the current branch",
    "think": "Reason through a question without creating an epic",
}


def assets(providers, *, native=False):
    """Yield destination relative to HOME and a Path or generated Markdown."""
    commands = CLAUDE / "commands"
    if "claude" in providers:
        for src in sorted(commands.iterdir()):
            if src.suffix == ".md" or src.name in ("configure", "implement"):
                yield ".claude/commands/" + src.name, src
        for name in ("CLAUDE.md", "bmad-template", "scripts/claude-feature",
                     "scripts/init-bmad", "skills/phased-deep-review"):
            yield ".claude/" + name, CLAUDE / name

        yield ".local/bin/claude-feature", CLAUDE / "scripts/claude-feature"
    if "codex" in providers:
        yield ".local/bin/codex-feature", CLAUDE / "scripts/codex-feature"

    if providers & {"codex", "opencode"}:
        yield ".local/bin/init-bmad", CLAUDE / "scripts/init-bmad"
        yield ".local/share/bmad/bmad-template", CLAUDE / "bmad-template"
        yield ".local/share/bmad/commands", commands
        yield ".local/share/bmad/phased-deep-review", CLAUDE / "skills/phased-deep-review"
        for command in sorted(commands.glob("*.md")):
            name = command.stem
            skill = (".config/opencode/skills/" if native else ".agents/skills/") + name
            if name in SHARED:
                yield skill + "/SKILL.md", (
                    f"---\nname: {name}\ndescription: {SHARED[name]}. Use for ${name}.\n---\n\n"
                    f"Read and follow `~/.local/share/bmad/commands/{name}.md`. "
                    "Treat $ARGUMENTS as the user's input. Use equivalent native tools and "
                    "resolve companion command files under ~/.local/share/bmad/commands/. "
                    "Follow AGENTS.md and CLAUDE.md when present. Use only the current "
                    "provider's attribution and respect project-specific exclusions.\n"
                )
            else:
                yield skill, ROOT / "skills" / name
            if "opencode" in providers:
                yield f".config/opencode/commands/{name}.md", (
                    f"---\ndescription: Run the BMAD {name} skill\n---\n\n"
                    f"Load the `{name}` skill using the skill tool and follow it. "
                    f"Treat this explicit /{name} request as `${name}` in the skill. "
                    "Use native tools for equivalent operations.\n\nArguments: $ARGUMENTS\n"
                )


def fingerprint(path):
    if path.is_symlink():
        return "link:" + os.readlink(path)
    if not path.exists():
        return None
    if path.is_file():
        return "file:" + hashlib.sha256(path.read_bytes()).hexdigest()
    if not path.is_dir():
        raise ValueError(f"Unsupported file type: {path}")
    entries = [(p.name, fingerprint(p)) for p in sorted(path.iterdir())]
    return "dir:" + hashlib.sha256(json.dumps(entries).encode()).hexdigest()


def check_parent(dest):
    # In particular, never install through the old whole-commands symlink.
    if ".." in dest.relative_to(HOME).parts or dest == HOME:
        raise ValueError(f"Invalid destination: {dest}")
    for parent in dest.relative_to(HOME).parents:
        path = HOME / parent
        if path.is_symlink():
            raise ValueError(f"Symlinked directory: {path}. Keep it or move it aside first.")
        if path.exists() and not path.is_dir():
            raise ValueError(f"Expected directory: {path}")


def save(records):
    STATE.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=STATE, delete=False) as tmp:
        json.dump(records, tmp, sort_keys=True, indent=2)
    Path(tmp.name).replace(MANIFEST)


def install(dest, src, link):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(src, str):
        dest.write_text(src)
    elif link:
        dest.symlink_to(src)
    elif src.is_dir():
        shutil.copytree(src, dest)
    else:
        shutil.copy2(src, dest)


def parse_args():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action not in ("install", "uninstall"):
        raise ValueError("Use ./install.sh or ./uninstall.sh")
    parser = argparse.ArgumentParser(prog=f"./{action}.sh")
    parser.set_defaults(action=action)
    parser.add_argument("--dry-run", action="store_true")
    if action == "uninstall":
        return parser.parse_args(sys.argv[2:])
    parser.add_argument("--providers", "--provider", default="claude",
                        help="comma-separated claude,codex,opencode or all")
    parser.add_argument("--all", action="store_true", help="install all providers")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--copy", action="store_true", help="independent copy")
    modes.add_argument("--link", action="store_true", help="link source files (default)")
    parser.add_argument("--force", action="store_true", help="back up conflicts before installing")
    args = parser.parse_args(sys.argv[2:])
    args.providers = PROVIDERS if args.all or args.providers == "all" else set(args.providers.split(","))
    if args.providers - PROVIDERS:
        parser.error("expected claude, codex, opencode or all")
    return args


def main():
    args = parse_args()
    removing = args.action == "uninstall"
    check_parent(MANIFEST)
    records = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    if removing:
        targets = dict.fromkeys(records)
    else:
        # A standalone OpenCode install must leave existing Codex skills alone.
        native = args.providers == {"opencode"} and not any(
            key.startswith(".agents/skills/") for key in records
        )
        targets = dict(assets(args.providers, native=native))
    pending = []
    conflicts = []
    for name, src in targets.items():
        if Path(name).is_absolute():
            raise ValueError(f"Invalid destination: {name}")
        dest = HOME / name
        if isinstance(src, Path) and not src.exists():
            raise ValueError(f"Missing source: {src}")
        check_parent(dest)
        current = fingerprint(dest)
        owned = name in records and records[name] == current
        if current and not owned:
            if removing:
                print("Keeping modified", dest)
                continue
            if not args.force:
                conflicts.append(str(dest))
                continue
        pending.append((name, src, current, owned))
    if conflicts:
        raise ValueError("Existing files (no changes made). Move aside or use --force to back up:\n"
                         + "\n".join(conflicts))

    backup = None
    for name, src, current, owned in pending:
        dest = HOME / name
        print("Remove" if removing else ("Install" if not current or owned else "Back up and install"), dest)
        if args.dry_run:
            continue
        if fingerprint(dest) != current:
            raise ValueError(f"Destination changed during installation: {dest}")
        if current:
            if not owned:
                STATE.mkdir(parents=True, exist_ok=True)
                if backup is None:
                    backup = Path(tempfile.mkdtemp(prefix="backup-", dir=STATE))
                    print("Backup directory", backup)
                (backup / name).parent.mkdir(parents=True, exist_ok=True)
                dest.rename(backup / name)
            elif dest.is_symlink() or dest.is_file():
                dest.unlink()
            else:
                shutil.rmtree(dest)
        if removing:
            del records[name]
        else:
            install(dest, src, not args.copy)
            records[name] = fingerprint(dest)
        save(records)
    if removing and not records and not args.dry_run and MANIFEST.exists():
        MANIFEST.unlink()
    if not removing:
        folders = "$HOME/.local/bin"
        if "claude" in args.providers:
            folders = "$HOME/.claude/scripts:" + folders
        print(f'Add to your shell if needed: export PATH="{folders}:$PATH"')


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
