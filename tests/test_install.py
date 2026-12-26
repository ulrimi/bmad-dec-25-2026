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

    def call(self, *args, ok=True):
        result = subprocess.run(args, cwd=self.project, env=dict(os.environ, HOME=str(self.home)),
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
        self.call(self.uninstaller)
        self.call(self.installer, "--provider", "opencode", "--copy")
        self.assertFalse((self.home / ".agents").exists())
        self.assertTrue((self.home / ".config/opencode/skills/merge/SKILL.md").exists())
        self.call(self.uninstaller)
        self.call(self.installer, "--providers", "codex")
        self.assertFalse((self.home / ".config/opencode/commands/merge.md").exists())
        self.assertTrue((self.home / ".agents/skills/merge/SKILL.md").exists())
        self.call(self.installer, "--provider", "unknown", ok=False)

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

    def test_scaffold(self):
        self.call(self.installer, "--provider", "codex", "--copy")
        self.assertFalse((self.home / ".claude").exists())
        self.call(self.init, "--dry-run", ok=False)
        self.call(self.init, "--non-interactive", "--specialists", "../bad", ok=False)
        self.assertFalse((self.project / "bmad").exists())
        name = 'A & B | "project" \\ path'
        self.call(self.init, "--non-interactive", "--stack", "typescript", "--name", name,
                  "--desc", "Text: #1 | &", "--specialists", "custom-role, qa", "--full")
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
        self.assertTrue((self.project / "bmad/config/source.yaml").is_file())
        self.assertIn("AGENTS.md", (self.project / ".gitignore").read_text())


if __name__ == "__main__":
    unittest.main()
