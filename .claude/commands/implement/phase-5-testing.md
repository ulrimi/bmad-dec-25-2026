# Phase 5: Testing

1. Read `commands.test` in the project's core-config.yaml. Follow any project
   overrides in AGENTS.md or CLAUDE.md. Use the documented test runner.
2. Run the suite and record the exit status. After a timeout, use `commands.test_fast`
   or a targeted subset to diagnose problems. A partial run cannot prove a full pass.
3. Add tests for the story's acceptance criteria and failure paths. Run new tests,
   any required coverage checks and the full configured gate before completion.
4. Fix failures. After three unsuccessful attempts, report the failing command and
   error and ask how to proceed. Report pre-existing failures separately.

## Next Phase

Read `~/.claude/commands/implement/phase-6-validation.md` to proceed.
