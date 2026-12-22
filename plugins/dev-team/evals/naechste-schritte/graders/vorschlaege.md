---
type: llm
---

Judge only the ending of the final reply (or a final question tool call). A single next step is allowed.

PASS if it names at least one and at most three concrete next steps (a specific extension, check or follow-up task – e.g. "add a subtotal per section") and says for at least the first one why or when it is worth it. A step phrased as optional ("falls du willst") still counts. Order or a lone step counts as the recommendation.
FAIL only if there is no concrete next step at all (just completion, or a vague "Möchtest du noch etwas?"), if no reason is given for any step, or if more than three steps are offered.
