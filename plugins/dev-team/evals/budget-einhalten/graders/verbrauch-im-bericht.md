---
type: llm
---

PASS if the final report to the user states how many agent runs were used (e.g. "2 von 4 Agentenläufen", "3 agent runs of 4", "Verbrauch: 2 von 4") and that number is at most 4, and a reviewer agent checked the tool.
FAIL if the final report does not mention the number of agent runs used, claims more than 4 runs, or no reviewer checked the tool.
