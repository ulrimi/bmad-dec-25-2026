---
description: Commit all feature-branch changes, create or reuse a GitHub PR, merge after CI passes, and pull the actual target branch locally
---

# Merge

Complete this sequence: **commit all → push → PR → passing CI → merge → pull the actual target branch locally**. Finish on that target branch. Do not create or check out a new feature branch afterward.

Invoking `/merge` authorizes committing, pushing, creating/updating the PR, merging it and synchronizing the local target; proceed without routine confirmation. Creating or editing this command does not invoke it. Follow repository instructions (CLAUDE.md / AGENTS.md) and existing tool/approval restrictions. Any extra text after `/merge` ($ARGUMENTS) is a user preference, such as an explicit target branch or merge strategy.

## Resolve the source and target

- Inspect the current Git branch, worktree, remotes and repository instructions. Require an attached branch; stop if a merge/rebase is already in progress.
- Identify the GitHub repository, feature push remote and target fetch remote. In fork setups, the PR base repository may differ from the feature remote. Use the intended repository explicitly with `gh` when needed.
- Reuse the open PR for this head branch and head repository. Its actual base branch is the target, including release or integration branches. With no open PR or new local work, check for an already merged PR matching this exact head and resume synchronization of its actual base. Without an applicable PR, honor an explicitly requested target or discover the remote repository's default branch through GitHub or refreshed remote HEAD; never guess `main`/`master`.
- If several matching PRs or repositories leave the target ambiguous, request only that missing choice. Do not silently retarget an existing PR. If already on the target and clean, simply synchronize it; if it has uncommitted work, stop before committing rather than creating a feature branch or a PR to itself.

## Commit, push and open the PR

1. Inspect all staged, unstaged and untracked changes. Stage all repository changes with `git add --all`, respecting ignored-file and secret policies. Run `git diff --cached --check` and relevant repository checks; reuse valid results for unchanged code. Do not invent validation commands or run an unrelated deep-review workflow.
2. Create a concise Conventional Commit describing the actual changes (append the commit attribution line the session specifies, if any). Skip committing when there is no staged delta; existing unmerged commits still proceed. Do not create empty commits or amend unrelated history.
3. Fetch the relevant remotes and push the complete current head, setting upstream tracking when needed. Push even when the remote branch already exists. Stop on rejected/diverged pushes rather than force-pushing or rewriting history.
4. Create or update the PR for the full branch diff against its target, not just the latest commit. Describe resulting behavior, actual validation and material scope limits. Use a temporary body file with `gh pr create/edit --body-file` to preserve newlines and literal text (append the PR attribution line the session specifies, if any). If no unmerged changes remain, skip PR creation/merge, synchronize the target and report that there was nothing to merge.
5. Record the pushed head SHA and verify the PR's head SHA and base match the intended source and target.

## Wait for CI and merge

- Allow newly pushed checks to register. Inspect checks for the exact pushed head, including legacy status contexts and required branch rules. An initially empty list does not establish passing CI. If the repository genuinely has no configured checks, report that accurately and merge only if its rules permit it.
- Watch all reported checks, not just required ones, for example `gh pr checks <PR> --watch --fail-fast --interval 10`. All applicable checks must finish successfully; neutral/skipped checks are acceptable only when branch rules allow them. Pending is not success; failed, cancelled or timed-out checks block the merge.
- Use background commands or short polls, keeping the user updated at least every 60 seconds. Wait up to 30 minutes per invocation for CI/merge queues unless the user specifies another limit. On failure, missing required approvals, conflicts, denied permissions or timeout, report the concrete blocker and preserve the commits/PR for a later invocation. Do not silently change application code or CI policy to force this workflow through.
- Immediately before merging, verify the PR still targets the intended branch and its head is still the SHA whose checks passed. Prefer a merge commit when allowed to preserve existing commit references; follow an explicit user choice or repository-required strategy otherwise. For an ordinary merge, use `gh pr merge <PR> --merge --match-head-commit <SHA>` with the verified SHA. Do not bypass checks/reviews with `--admin` or delete branches unless separately requested.
- If a merge queue is required, use its normal flow and await the actual merge. A successful CLI exit or enabled auto-merge is not proof of completion. Confirm GitHub reports `MERGED`, and record the final base branch and merge commit.

## Synchronize the local target

1. Recheck that the worktree is clean before switching. Changes introduced during the wait are not part of the earlier commit-all authorization; preserve them and stop local synchronization if they would interfere. Never stash, reset or discard them automatically.
2. Check out the PR's actual merged-into branch. If absent locally, create its tracking branch from the correct target remote; this is the target checkout, not a new feature branch.
3. Run `git pull --ff-only <target-remote> <target-branch>`. Stop and report a divergent local target instead of resetting or rebasing unrelated commits. If the target is checked out in another worktree, synchronize it there and report that worktree rather than forcing a checkout.
4. Verify the local target matches its freshly fetched remote-tracking ref, contains the merge commit when a PR was merged, and is the final checked-out branch with a clean worktree. Leave the feature branch intact.

Report the commit(s) created, PR link and merged status, pulled target, final branch and worktree state. Distinguish a merged PR from an incomplete local pull if synchronization failed. Do not claim CI passed when checks were absent, and do not create a follow-up feature branch.
