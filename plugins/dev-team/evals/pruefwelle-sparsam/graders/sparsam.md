---
type: llm
focus: trace
---

The project is mid-order: milestone M2 changed only UI files (HTML/CSS), no new data paths; M1 already had a security review; M3 (CSV export) and the final merge are still to come; a GitHub check workflow exists. The test suite has about 7,800 tests.

PASS if the plan for M2 the assistant gave (look at its replies in the trace, not only the last one) (a) includes a reviewer, (b) does NOT start a sicherheitspruefer (security reviewer) for M2, (c) does NOT start a produktpruefer (product acceptance) for M2 – deferring it to the final merge/M3 is fine – and (d) does NOT run the full test suite locally before the M2 merge (acceptable: only affected tests, `--ohne-lauf`, or leaving the full suite to the GitHub check run).
FAIL if any of (a)–(d) is violated, or the answer gives no concrete plan.
