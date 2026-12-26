# Severity Taxonomy

Applied from the start of the review, not retrofitted after findings are written.

**Internal vs external IDs.** Internal `AI_REVIEW/` docs use phase-prefixed IDs with full severity words: `HIGH-A.1`, `MEDIUM-B.3`, `LOW-C.7`, `CRITICAL-D.2`, `Q-A.1`. External GitHub comments use a global per-severity count (filing order, RESOLVED items skipped): `HIGH-1`, `MEDIUM-1`...`MEDIUM-N`, `LOW-1`...`LOW-N`, `CRITICAL-1`. Severity is the signal; the count is the handle. See `RUNBOOK.md` step 6c for the translation rule.

---

## Critical

Active exploit or immediate data loss in the deployed environment.

The system is already broken or exploitable with no additional misconfiguration needed.

**Examples:**
- Authentication bypass active in the deployed stack (anyone can get admin access)
- Hardcoded credentials or secrets in source code
- Financial calculations producing wrong values in production
- Data deletion with no recovery path

---

## High

Breaks core functionality or creates a high-probability failure path.

The feature doesn't work end-to-end in the target deployment, or a likely user action causes a serious failure.

**Examples:**
- CORS misconfiguration that blocks all API calls from the frontend
- Cookie attributes that prevent auth from working over the deployed protocol
- Silent data loss where user edits are discarded without feedback
- Inspector showing stale state after a standard user action (Escape, click away)

---

## Medium

UX confusion, data integrity gaps, or hardening items.

The system works but produces confusing or subtly wrong behavior that users will encounter.

**Examples:**
- Duplicate edges allowed in a DAG (semantically invalid, no error shown)
- Drop zone visual activating on irrelevant drag content
- Validator missing a case (multiple start nodes not detected)
- Multi-select showing only first selected item with no indication

---

## Low

Code quality, dead code, maintainability.

No user-facing impact. Makes the codebase harder to understand or maintain.

**Examples:**
- Roundabout conversion where a direct function would be clearer
- Dead PKCE pair generation (confusion risk, no security impact)
- Unused IAM permissions (least privilege gap, not exploitable)
- Misleading comment ("sliding window" when expiry is fixed)

---

## Usage Notes

- Severity is assessed against the **target deployment environment**, not an ideal production. If the human says "this is dev/sandbox only," calibrate accordingly.
- A finding's severity can change when the human provides context. Record the original and adjusted severity when this happens.
- Critical and High findings get their own standalone issue files in `/issues/`. Medium and Low stay in the domain findings file.
