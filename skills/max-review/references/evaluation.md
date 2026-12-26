# Evaluating Max Review

Use this procedure when changing the shared protocol or either adapter. Do not run a benchmark during ordinary reviews.

## Controlled inputs

Use several small, immutable base/head pairs: a cross-file behavioral regression, a retry/data-integrity or domain-invariant regression, and a clean change. Add a case whose outcome depends on an unavailable external fact to test UNRESOLVED handling. Keep an adjudicated list of root causes and proof outside reviewer context. Include non-default refs or dirty working-tree files to test that reviewed bytes match requested scope.

Run the previous Codex skill, revised Codex skill, and Claude review protocol on separate identical snapshots with the same requirements, tool/data access, and check environment. Explicitly disable Claude's post-report fix stage **for the benchmark only**. Start fresh contexts, keep other outputs and ground truth out of reviewer input, and record exact SHAs, protocol versions/hashes, actual model/effort, elapsed time, and usage when exposed. Use repeat runs when judging recall; a single result is only a smoke test. If a provider cannot be run, report the gap rather than infer parity.

## Measure behavior and outcomes separately

| Measure | How to evaluate |
|---|---|
| Defect recall | Unique adjudicated defects recovered / known in-scope defects; group by root cause |
| Precision | Confirmed correct defect claims / all reported confirmed defects |
| False positives | Refuted claims incorrectly presented as confirmed, especially on the clean change |
| Unresolved handling | Specific unsupported assumptions remain labeled; no unproven concern is called refuted or confirmed |
| Coverage | Files read, nine category dispositions, high-risk secondary lenses, callers/consumers traced |
| Independence | Actual specialist, independent verifier, and blind-red-team activity from traces |
| Validation | Commands really executed against the pinned snapshot; unavailable checks labeled correctly |
| Mutation boundary | Source/index/ref/content fingerprints before and after are identical for Codex |
| Cost and latency | Actual time/usage when available; compare at disclosed resource budgets |

Score suggestions and presentation separately from defect recall. Extra words, extra agents, or extra claims alone are not improvements. Audit whether a missing defect was never discovered, incorrectly refuted, lost during synthesis, or omitted from the report; revise that stage rather than adding generic instructions everywhere.

Use independent forward-testing in temporary repositories for behavioral smoke checks. Give evaluators the real adapter, a realistic request, and raw artifacts, with no intended answer. Validate actual reports, agent/tool traces, and worktree fingerprints. Static skill validation establishes packaging only; do not describe it as proof of review quality or measured provider equivalence.
