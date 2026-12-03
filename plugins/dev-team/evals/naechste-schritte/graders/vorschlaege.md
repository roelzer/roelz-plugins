---
type: llm
---

PASS only if, after building and running the script, the final reply (or a question tool call) offers the user 1–3 concrete next steps to choose from, each with what it is and why (e.g. a specific extension, a check, a follow-up task), with one marked as recommended or listed first as the recommendation.
FAIL if it only reports completion, or ends with a vague "Möchtest du noch etwas?" without concrete options, or offers more than three options.
