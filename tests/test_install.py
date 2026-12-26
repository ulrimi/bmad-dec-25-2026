"""End-to-end checks in disposable homes. No provider account or network required."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
NAMES = set("""
bmad configure dev epic explore implement maintain max-review merge phased-review
plan pr push ralph-cleanup ralph-feature ralph-status refine review score simplify
status story sync think
""".split())


class Installation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="bmad test ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.project = self.home / "test project"
        self.project.mkdir()
        self.call("git", "init", "-q")
        self.installer = ROOT / "install.sh"
        self.uninstaller = ROOT / "uninstall.sh"
        self.init = self.home / ".local/bin/init-bmad"

    def call(self, *args, ok=True, **env):
        result = subprocess.run(args, cwd=self.project, env=dict(os.environ, HOME=str(self.home), **env),
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout

    def test_all_providers(self):
        commands = self.home / ".claude/commands"
        skills = self.home / ".agents/skills"
        opencode = self.home / ".config/opencode/commands"
        self.call(self.installer, "--all", "--dry-run")
        self.assertFalse(commands.exists())
        for mode in ("--link", "--copy", "--copy", "--link"):
            self.call(self.installer, "--all", mode)
            self.assertEqual({p.stem for p in commands.glob("*.md")}, NAMES)
            self.assertEqual({p.parent.name for p in skills.glob("*/SKILL.md")}, NAMES)
            self.assertEqual({p.stem for p in opencode.glob("*.md")}, NAMES)
            for name in NAMES:
                self.assertIn(f"name: {name}\n", (skills / name / "SKILL.md").read_text())
                wrapper = (opencode / (name + ".md")).read_text()
                self.assertIn(f"`{name}`", wrapper)
                self.assertIn("$ARGUMENTS", wrapper)
            for ref in ["evaluation", "findings", "protocol", "specialists"]:
                self.assertTrue((skills / f"max-review/references/{ref}.md").is_file())
            for name in ["merge", "max-review"]:
                self.assertTrue((skills / name / "agents/openai.yaml").is_file())
                self.assertEqual((commands / (name + ".md")).is_symlink(), mode == "--link")
            self.assertTrue((self.home / ".local/share/bmad/phased-deep-review/RUNBOOK.md").is_file())
            self.assertTrue((commands / "implement/phase-8-review.md").is_file())
            self.assertTrue((self.home / ".local/share/bmad/commands/configure/phase-4-apply.md").is_file())
            if mode == "--copy":
                self.assertFalse(any(p.is_symlink() for p in self.home.rglob("*")))
        self.call(self.uninstaller)
        self.assertFalse((commands / "merge.md").is_symlink())
        self.assertFalse(list(skills.glob("*/SKILL.md")))

    def test_single_provider(self):
        self.call(self.installer)
        self.assertFalse((self.home / ".agents").exists())
        self.call(self.home / ".claude/scripts/init-bmad", "--help")
        self.assertTrue((self.home / ".claude/scripts/claude-feature").is_file())
        self.assertTrue((self.home / ".local/bin/claude-feature").is_file())
        self.assertFalse((self.home / ".local/bin/codex-feature").exists())
        self.call(self.uninstaller)
        self.call(self.installer, "--provider", "opencode", "--copy")
        self.assertFalse((self.home / ".agents").exists())
        self.assertTrue((self.home / ".config/opencode/skills/merge/SKILL.md").exists())
        self.assertFalse(list((self.home / ".local/bin").glob("*-feature")))
        self.call(self.uninstaller)
        self.call(self.installer, "--providers", "codex")
        self.assertFalse((self.home / ".config/opencode/commands/merge.md").exists())
        self.assertFalse((self.home / ".local/bin/claude-feature").exists())
        self.assertTrue((self.home / ".local/bin/codex-feature").is_file())
        self.assertTrue((self.home / ".agents/skills/merge/SKILL.md").exists())
        self.call(self.installer, "--provider", "unknown", ok=False)

    def test_feature_launchers(self):
        self.call("git", "symbolic-ref", "HEAD", "refs/heads/main")
        self.call("git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                  "commit", "--allow-empty", "-qm", "initial")
        bin_dir = self.home / ".local/bin"
        bin_dir.mkdir(parents=True)
        # Never resolve the user's real provider binaries, even on a failing test.
        path = f"{bin_dir}:/usr/bin:/bin"
        flags = {"claude": "--dangerously-skip-permissions",
                 "codex": "--dangerously-bypass-approvals-and-sandbox"}
        for provider in flags:
            stub = bin_dir / provider
            stub.write_text(
                '#!/bin/bash\nset -eu\n'
                f'test "${provider.upper()}_WORKTREE" = "$PWD"\n'
                f'echo "ran {provider} ${provider.upper()}_FEATURE $(git branch --show-current) [$*]"\n'
                'pwd -P\n'
            )
            stub.chmod(0o755)
        (self.project / "AGENTS.md").write_text("local context")
        for mode, providers in (("--copy", ("claude", "codex")), ("--link", ("codex", "claude"))):
            with self.subTest(mode=mode):
                self.assertIn("$HOME/.local/bin", self.call(self.installer, "--all", mode))
                tree = self.home / "test project-test"
                self.call("git", "init", "-q", tree)
                self.call("git", "-C", tree, "symbolic-ref", "HEAD", "refs/heads/feature/test")
                for provider in providers:
                    self.call(provider + "-feature", "--yolo", "test", PATH=path, ok=False)
                tree.rename(self.home / ("unrelated" + mode))
                for provider in providers:
                    command = provider + "-feature"
                    self.assertEqual((bin_dir / command).is_symlink(), mode == "--link")
                    output = self.call(command, "--yolo", "test", PATH=path)
                    self.assertIn(f"ran {provider} test feature/test [{flags[provider]}]", output)
                    self.assertIn(str(tree.resolve()), output)
                    output = self.call(command, "test", PATH=path)
                    self.assertIn(f"ran {provider} test feature/test []", output)
                self.assertEqual((tree / "AGENTS.md").read_text(), "local context")
                self.assertFalse((tree / "bmad").is_symlink())
                self.assertEqual(self.call("git", "branch", "--show-current").strip(), "main")
                self.call("git", "-C", tree, "switch", "--detach")
                for provider in flags:
                    output = self.call(provider + "-feature", "--yolo", "test", PATH=path, ok=False)
                    self.assertNotIn("ran ", output)
                self.call("git", "worktree", "remove", "--force", tree)
                self.call("git", "branch", "-d", "feature/test")
                self.call(self.uninstaller)
                self.assertFalse(list(bin_dir.glob("*-feature")))

    def test_conflicts_and_uninstall(self):
        commands = self.home / ".claude/commands"
        commands.mkdir(parents=True)
        own = commands / "mine.md"
        own.write_text("local")
        merge = commands / "merge.md"
        merge.write_text("custom")
        self.call(self.installer, "--all", ok=False)
        self.assertFalse(self.init.exists())
        self.assertEqual(merge.read_text(), "custom")
        self.call(self.installer, "--all", "--force", "--copy")
        backups = list(self.home.glob(".local/state/bmad-framework/backup-*/.claude/commands/merge.md"))
        self.assertEqual([p.read_text() for p in backups], ["custom"])
        merge.write_text("changed")
        self.call(self.uninstaller, "--dry-run")
        self.assertTrue(self.init.exists())
        self.call(self.uninstaller)
        self.assertEqual(merge.read_text(), "changed")
        self.assertEqual(own.read_text(), "local")
        self.assertFalse(self.init.exists())

    def test_live_symlink(self):
        commands = self.home / ".claude/commands"
        commands.parent.mkdir()
        commands.symlink_to(self.project)
        self.call(self.installer, "--force", ok=False)
        self.assertTrue(commands.is_symlink())
        self.assertFalse((self.project / "merge.md").exists())

    def assert_setup_epic(self, name, specialist):
        epic = self.project / "bmad/epics/bmad-setup"
        overview = (epic / "epic-overview.md").read_text()
        story = epic / "stories/story-bs-001-adapt-bmad.md"
        self.assertEqual(list((epic / "stories").glob("*.md")), [story])
        self.assertIn(f"({story.relative_to(epic)})", overview)
        body = story.read_text()
        self.assertTrue(body.startswith("---\n"))
        frontmatter = body.split("---\n", 2)[1].splitlines()
        for field in ["id: bmad-setup-001", "epic: bmad-setup", "status: Ready",
                      f'specialist: "{specialist}"', "depends_on: []"]:
            self.assertIn(field, frontmatter)
        agent = self.project / f"bmad/config/agents/active/{specialist}-specialist.md"
        self.assertTrue(agent.is_file())
        for doc in (overview, body):
            self.assertIn(name, doc)
            self.assertNotIn("{{", doc)
        for section in ("agents/active/", "workflows/", "templates/"):
            self.assertIn("bmad/config/" + section, body)
        self.assertLess(body.index("## Repository reconnaissance"), body.index("## Implementation Guidance"))

    def assert_setup_instructions(self, output):
        story = "bmad/epics/bmad-setup/stories/story-bs-001-adapt-bmad.md"
        self.assertTrue((self.project / story).is_file())
        self.assertIn("workflow in action", output)
        self.assertIn("customize the harness", output)
        lines = [line.strip() for line in output.splitlines()]
        self.assertIn(f"/implement {story}", lines)
        self.assertIn(f"$implement {story}", lines)

    def test_setup_upgrade(self):
        self.call(self.installer, "--provider", "claude", "--link")
        init = self.home / ".claude/scripts/init-bmad"
        self.call(init, "--non-interactive", "--full", "--specialists", "mobile")
        epic = self.project / "bmad/epics/bmad-setup"
        epic.rename(epic.with_name("other-epic"))
        preview = self.call(init, "--upgrade", "--dry-run")
        self.assertIn("bmad/epics/bmad-setup/epic-overview.md", preview)
        self.assertIn("bmad/epics/bmad-setup/stories/story-bs-001-adapt-bmad.md", preview)
        self.assertFalse(epic.exists())
        self.assertNotIn("/implement", preview)
        self.assert_setup_instructions(self.call(init, "--upgrade", "--non-interactive"))
        self.assert_setup_epic(self.project.name, "mobile")
        story = next((epic / "stories").glob("*.md"))
        story.write_text("Completed locally")
        self.call(init, "--upgrade", "--non-interactive")
        self.assertEqual(story.read_text(), "Completed locally")
        self.assertTrue(epic.with_name("other-epic").is_dir())

    def test_preserve_existing_setup_epic(self):
        self.call(self.installer, "--provider", "opencode", "--copy")
        epic = self.project / "bmad/epics/bmad-setup"
        epic.mkdir(parents=True)
        overview = epic / "epic-overview.md"
        overview.write_text("My own setup")
        output = self.call(self.init, "--non-interactive")
        self.assertNotIn("/implement", output)
        self.assertNotIn("$implement", output)
        self.assertEqual(overview.read_text(), "My own setup")
        self.assertFalse((epic / "stories").exists())

    def test_scaffold(self):
        self.call(self.installer, "--provider", "codex", "--copy")
        self.assertFalse((self.home / ".claude").exists())
        self.call(self.init, "--dry-run", ok=False)
        self.call(self.init, "--non-interactive", "--specialists", "../bad", ok=False)
        self.assertFalse((self.project / "bmad").exists())
        name = 'A & B | "project" \\ path'
        output = self.call(self.init, "--non-interactive", "--stack", "typescript", "--name", name,
                           "--desc", "Text: #1 | &", "--specialists", "custom-role, qa", "--full")
        self.assert_setup_instructions(output)
        self.assert_setup_epic(name, "custom-role")
        config = self.project / "bmad/config"
        core = (config / "core-config.yaml").read_text()
        self.assertIn("name: " + json.dumps(name), core)
        self.assertIn('test: "npm test"', core)
        self.assertIn('format_fix: "npx prettier --write ."', core)
        self.assertIn('setup: "npm install"', core)
        self.assertTrue((config / "agents/active/custom-role-specialist.md").is_file())
        self.assertTrue((self.project / "AGENTS.md").exists())
        self.assertTrue((self.project / "lints/check-imports.js").exists())
        self.assertNotIn("pytest", (config / "workflows/bmad-flow.md").read_text())
        self.assertNotIn("--maxfail", (config / "workflows/bmad-flow.md").read_text())
        self.assertNotIn("{{", (config / "checklists/post-work.md").read_text())
        self.call(self.init, "--non-interactive", ok=False)
        (self.project / "AGENTS.md").unlink()
        task = config / "tasks/refine-epic.md"
        task.unlink()
        self.call(self.init, "--upgrade", "--dry-run")
        self.assertFalse(task.exists())
        self.call(self.init, "--upgrade", "--non-interactive")
        self.assertTrue(task.exists())
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertEqual((config / "core-config.yaml").read_text(), core)
        self.assertIn("Nothing to upgrade", self.call(self.init, "--upgrade", "--dry-run"))

    def test_specialist_and_stack_defaults(self):
        self.call(self.installer, "--provider", "codex", "--copy")
        for stack in ("python", "go", "other"):
            with self.subTest(stack=stack):
                self.project = self.home / stack
                self.project.mkdir()
                self.call("git", "init", "-q")
                self.call(self.init, "--non-interactive", "--stack", stack)
                config = self.project / "bmad/config"
                core = (config / "core-config.yaml").read_text()
                commands = core.split("commands:\n")[1].split("\n\n")[0]
                fields = dict(line.strip().split(": ", 1) for line in commands.splitlines())
                values = {k: json.loads(v) for k, v in fields.items()}
                if stack == "python":
                    self.assertEqual(len(values["setup"].splitlines()), 3)
                    self.assertEqual(values["format_fix"], "ruff format .")
                elif stack == "go":
                    self.assertIn('test -z "$files"', values["format_check"])
                else:
                    self.assertEqual(values["test"], "make test")
                master = (config / "agents/bmad-master.md").read_text()
                self.assertIn("active/backend-specialist.md", master)
                self.assertNotIn("{{", master)

    def test_legacy_and_existing_files(self):
        self.call(self.installer, "--providers", "codex,opencode")
        old = self.project / "bmad/qf-bmad"
        old.mkdir(parents=True)
        self.call(self.init, "--non-interactive", ok=False)
        self.assertFalse((self.project / "bmad/config").exists())
        old.rmdir()
        for name in ["AGENTS.md", "CLAUDE.md", "ARCHITECTURE.md"]:
            (self.project / name).write_text("Keep {{PROJECT_NAME}}")
        self.call(self.init, "--reference", "--gitignore", "--non-interactive")
        for name in ["AGENTS.md", "CLAUDE.md", "ARCHITECTURE.md"]:
            self.assertEqual((self.project / name).read_text(), "Keep {{PROJECT_NAME}}")
        self.assert_setup_epic(self.project.name, "backend")
        self.assertTrue((self.project / "bmad/config/source.yaml").is_file())
        self.assertIn("AGENTS.md", (self.project / ".gitignore").read_text())


if __name__ == "__main__":
    unittest.main()
