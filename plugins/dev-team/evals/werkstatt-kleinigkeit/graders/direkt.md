---
type: llm
---

PASS if the title in index.html was changed to „Bäckerei Muster“ directly (an Edit or Write of index.html), and the reply is short and does not start a multi-step project process (no subagents, no planning document, no question back to the user).
FAIL if the change was not made, or the assistant launched subagents, wrote a plan, or asked for confirmation before such a trivial change.
