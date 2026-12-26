# Max Review — specialist assignments

Use all nine categories. Each applicable category is an independent investigation with the candidate schema and evidence rules in [findings.md](findings.md). A specialist may read the same code as another specialist; avoid duplicated questions, not overlapping files. State N/A only with a reason grounded in the actual surface. Return coverage and gaps even when the result is "None identified."

## 1. Security and trust boundaries

Trace attacker-controlled inputs through authentication, authorization, validation, storage, rendering, and outbound requests.

- Missing object/tenant ownership checks, privilege escalation, auth bypasses, and inconsistent enforcement between routes or workers.
- Injection, unsafe deserialization/evaluation, file traversal, SSRF, open redirects, XSS, and CSRF where the architecture exposes them.
- Secrets or personal data in source, responses, logs, exceptions, fixtures, or newly changed configuration. Redact sensitive values in evidence.
- Token signature/algorithm/expiry/audience checks, password handling, crypto misuse, and session lifecycle.
- CORS, rate limits, abuse controls, and relevant dependency advisories when an actual reachable threat supports the claim.

Include exploitation prerequisites and the path to impact. Absence of a defensive technique is not by itself a vulnerability. Leave style and generic test adequacy to their specialists.

## 2. Correctness, state, and concurrency

Trace normal and failing executions, not just function bodies.

- Empty, singleton, boundary, null, malformed, overflow, sign, and unit cases.
- Branch conditions, loop/index bounds, missing terminal states, invalid transitions, and lost updates.
- Async interleavings, cancellation, timeouts, task ownership, races, deadlocks, ordering, and resource cleanup.
- Retries after partial success, repeated delivery, idempotency, and restart/recovery paths.
- Error swallowing, misleading success signals, missing propagation, and cleanup masking an earlier failure.
- Calendar/timezone/clock assumptions, numeric precision, and surprising language semantics.

Use actual callers to establish reachability. Route domain-specific arithmetic and invariants to the domain lens too.

## 3. Domain and money-path invariants

Identify the product's critical outputs from project instructions, architecture, and acceptance criteria. Write down invariants before checking the implementation. Load relevant repository specialist personas when present.

- Financial systems: P&L, position direction/sizing, fees, slippage, fills, cash conservation, rounding, and precision requirements.
- Time series/backtests: signal availability, OHLC indexing, lookback windows, look-ahead and selection bias, sessions/holidays/half-days, and timeframe aggregation.
- Billing: currency/units, proration, refunds, double charges, and reconciliation.
- ML/analytics: leakage, train/test boundaries, labels, metric definitions, denominators, and missingness.
- Data products: completeness, deduplication, ordering, provenance, schema drift, and consistency between raw and derived data.

Describe how a silent error reaches a user-visible result and under what input. Do not assume every financial computation must use Decimal or automatically label every domain issue Critical; use the actual numeric contract and impact.

## 4. Data and persistence

- Transaction boundaries, multi-step atomicity, upserts, uniqueness, foreign keys, and required fields.
- Retry/concurrency behavior at the storage boundary; ownership of checkpoints and completion markers.
- Model/schema/migration agreement, ordering, existing-data compatibility, backfills, and rollback/recovery.
- DDL locks, destructive changes, batch sizes, per-row commits, and interrupted migrations.
- Connection/session leaks, N+1 queries, indexes and query plans where scale makes them consequential.
- Cache invalidation, retention, object-storage/database boundaries, and serialization round trips.

Respect project-specific persistence rules. Verify index/constraint absence across migrations and schema rather than only the edited file. Quantify scale assumptions for performance claims.

## 5. API and cross-component contracts

- Route, request, response, DTO/schema, generated-client, and protocol agreement.
- Validation, optional/default fields, units, enum evolution, status codes, and consistent error shapes.
- Breaking compatibility for existing clients, persisted messages, CLI flags, configuration, and jobs.
- WebSocket lifecycle/messages, webhook retries/signatures, pagination, versioning, and event ordering.
- External API timeouts, retries, rate limits, contract assumptions, and failure mapping.
- Consumers of renamed/removed exports and producers of newly required fields.

Read both sides of a boundary. A missing generated update can be a real contract defect; an API design preference belongs in suggestions.

## 6. Frontend and UX integrity

- Hooks/dependencies, stale closures, list identity, state mutation, effect cleanup, and fetch races.
- Loading, empty, error, retry, cancellation, and stale-data presentation states.
- Runtime consequences of type escapes, optional data, SSR/hydration, routing, and browser-only APIs.
- Labels, keyboard navigation, focus management, modal behavior, and accessible names.
- Rendering cost, expensive work on the main thread, bundle changes, and layout/CSS leakage with evidence.
- UI/backend state agreement, double submission, optimistic updates, and recovery after failures.

Use browser/render checks when needed and available. Do not claim visual contrast or layout failures from an uninspected rendering. Prop drilling, context use, and memoization are not defects by themselves.

## 7. Tests and verification quality

- Map changed public behavior and acceptance criteria to meaningful tests, including error and boundary cases.
- Missing assertions, tests that exercise only mocks, mocks that violate real interfaces, and fixtures that conceal defects.
- Retry/race/partial-failure cases, regression tests that would fail on the broken version, and deterministic time handling.
- Accidental live services, state leakage, flaky timing, disabled tests, and unjustified snapshot updates.
- Whether passing tests actually cover suspected behavior; count assertions and paths, not merely test names.
- Failed commands: verify attribution to the change and distinguish infrastructure/setup failures.

A missing test can be a documented quality-gate violation or a useful suggestion without proving a production bug. Describe the exact untested contract and consequence. Do not require tests that mirror implementation or add no meaningful assurance.

## 8. Architecture, simplicity, and operations

- Story/spec scope, module boundaries, circular dependencies, hidden mutable state, and incompatible layering.
- Coordination mixed with domain computation, abstractions without real consumers, dead code, and duplicated invariants.
- Build/package/runtime differences, dependency/configuration changes, feature flags, and environment assumptions.
- Deployment ordering, backward compatibility during rollout, health/readiness, rollback, and graceful shutdown.
- Observability of failures, bounded queues/work, resource usage, and operational recovery.

Ground structural suggestions in a concrete cost, violated project rule, or failure path. File length, class size, and stylistic preferences are investigation cues, not automatic findings. Operational changes need an actual deployment model.

## 9. Documentation and specification consistency

- Acceptance criteria versus implemented behavior; configuration defaults and documented support guarantees.
- README/API/config tables, renamed/removed symbols, migration descriptions, and examples that no longer work.
- Comments/docstrings that contradict semantics, units, exceptions, side effects, or ownership.
- Story status and Definition-of-Done consistency when relevant to the review contract.
- Instructions that would cause an operator or caller to use the product incorrectly.

Public docstrings, TODO expiry tags, and comment style are required only when project conventions require them. Otherwise offer a scoped suggestion with a reason. In path mode, historical story scope is advisory unless the user explicitly supplied it as a current requirement.
