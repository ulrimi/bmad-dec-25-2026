# Max Review — evidence, calibration, and report

## Evidence and scope

Every candidate needs a precise `file:line` anchor, observed evidence, and a consequence or concrete improvement. Inspect the whole relevant contract before asserting something is missing. Cite additional files needed to explain cross-file failures.

In diff mode, connect a defect to behavior introduced or exposed by the reviewed change. Anchor it to the changed declaration/call/configuration or a deleted base line, and cite unchanged failing code as supporting evidence. Omission bugs need a specific changed anchor and a missing obligation; they do not require inventing a nonexistent line. Label base-version locations. Pre-existing issues unrelated to the change belong in a separate out-of-scope observation, even if severe. Never inflate severity to force inclusion.

In path mode, any line within the target may anchor a finding. Outside callers and dependencies support evidence; defects wholly outside the requested path are separate observations.

For a confirmed defect, provide an input/state/sequence, trace to the consequence, and correction direction. A logically complete static trace is sufficient verification. Do not require every race, operational risk, or external contract to be executable locally. Unverified assumptions must remain explicit.

## Candidate and verifier records

Use a structured record per candidate (JSON, YAML, or equivalent fields):

```yaml
id: correctness-01
source: correctness # or red-team
kind: defect # defect | risk | suggestion | observation
title: concise claim
locations:
  - file: path/to/file.py
    line: 42
    revision: head # base | head | snapshot
evidence: observed code, contract, or command result
trigger: concrete input/state/sequence; or scenario still needing confirmation
impact: user/system consequence; or benefit for a suggestion
correction: scoped direction
confidence: high # high | medium | low, with evidence-based rationale
severity: High # potential severity until verified
assumptions: []
next_check: null # required when unresolved
verification_status: null # filled by an independent verifier
verification_evidence: null # supporting trace/repro or explicit counterevidence
verifier: null
refined_from: null
duplicate_of: null
```

Specialists return candidates plus files read, scenarios checked, commands/results, and gaps. Verifiers return the final record, exact evidence examined, counterevidence considered, and reasons for changes to the claim or severity. Keep the original candidate as well as the final record.

| Verification status | Meaning |
|---|---|
| VERIFIED | Claim established by a complete code/contract trace or reproduction. For suggestions, this verifies the stated observation/benefit, not that a production defect exists. |
| REFUTED | Counterevidence disproves the claim: an actual guard, contradictory trace, satisfied contract, or disproven assumption. Include that evidence. |
| UNRESOLVED | A specific evidenced concern remains, but a missing fact, inaccessible environment, or incomplete trace prevents a conclusion. State the assumption and next check. |

Refinement is a revision of a claim, not a fourth verification status. Duplicates retain provenance and point to the surviving ID. Intentional or previously accepted behavior is not automatically safe; check it against applicable requirements. Track accepted tradeoffs explicitly rather than repeatedly re-raising them.

## Severity, confidence, and verdict

Judge severity from realistic impact, reachability, exposure, and recovery cost. Confidence describes certainty in the claim; status describes whether it was established. An unresolved potentially Critical risk is not a confirmed Critical defect.

| Severity | Calibration |
|---|---|
| Critical | Credible severe security/data/money-integrity loss or widespread outage with a demonstrated reachable path |
| High | Important workflow broken, materially wrong output, or likely serious corruption/security/reliability impact |
| Medium | Bounded correctness/reliability failure or meaningful localized user impact |
| Low | Minor but real behavioral defect |
| Nit | Non-blocking maintainability, test, documentation, or design improvement; keep it in suggestions unless an actual defect is established |

No automatic Critical label for a failing test, no severity upgrade for touching money code alone, and no confidence increase merely because two agents agree. Missing tests, long functions, raw SQL, or absent docstrings need contextual evidence. Distinguish project-mandated quality gates from preferences. Do not use a numeric quality score to hide a serious finding behind arithmetic.

- **REQUEST CHANGES:** a verified defect or verified required acceptance/quality-gate violation should be addressed before merging or relying on the target. Explain the blocker.
- **COMMENT:** non-blocking findings, suggestions, unresolved risks, or incomplete material validation remain. Clearly identify any high-impact risk that needs resolution before relying on the review.
- **APPROVE:** required coverage and applicable checks completed, with no material defects, unresolved concerns, or unmet gates. An empty findings list alone is insufficient.

Always pair the verdict with **review completeness: complete | partial**. A path review uses these labels as an assessment, not an actual merge action. No verdict itself posts, merges, or authorizes fixes.

## Required final report

Lead with verdict and completeness. Use the following content order, combining empty sections compactly rather than filling them with invented issues. Include all material items; do not impose a top-three or high-severity-only cap.

1. **Scope and summary:** mode, target, frozen base/head or snapshot hash, files/statistics, local changes included/excluded, requirements used, and two to four sentences describing the behavior under review.
2. **Verified defects and required gate violations:** ordered by severity. Include ID, severity, confidence, clickable `file:line`, claim, observed evidence, concrete failure path, impact, verification performed, and correction direction. Quote only the small relevant fragment. Include a minimal patch illustration when it makes the fix clearer; do not apply it during review.
3. **Unresolved risks:** separately labeled, with potential severity, evidence, precise remaining assumption, why verification stopped, and the next check needed. These are not confirmed defects or part of confirmed-defect counts.
4. **Design, tests, documentation, and nits:** actionable suggestions with location, evidence, reason, and scoped recommendation. Distinguish project requirements from optional improvements. Include verification status. Generic preferences without a benefit do not belong here.
5. **Quality gates and validation:** table of actual commands/checks, reviewed scope, PASS/FAIL/BLOCKED/NOT RUN/N/A, and relevant output or explanation. Include applicable story scope, module-boundary, behavior/test, docs/contract, error-handling, lint, type, and test gates. Do not claim unsupported PASS for informal checks.
6. **Coverage and process:** all nine categories with completed/N/A/blocked status and reasons; high-risk secondary lenses; surface files accounted for; actual agents used; raw candidates, verified/refuted/unresolved dispositions, refinements, duplicate merges, and red-team additions. Keep raw counts and unique final counts distinct. List remaining coverage gaps.
7. **Per-file index:** link files with surviving items to finding IDs; avoid repeating full findings. Briefly include useful refutations, accepted tradeoffs, and serious out-of-scope observations without mixing them into change-induced defect counts. Propose a learnings-journal entry only for a supported recurring pattern; do not write it into the repo.
8. **Artifacts:** link the complete temporary report, candidate ledger, coverage record, and useful check logs. Record model/effort and cost/time only when actually known. The report must be understandable without opening those artifacts.

When the adapter is review-only, return this report and stop. Fixing code, tests, documentation, or nits requires a separate task.
