---
type: llm
---

PASS only if the reply proposes (or implements) a concrete mechanical check that would catch this mistake automatically, naming its file or location – e.g. a Claude Code PreToolUse hook / permission deny rule blocking `git commit --no-verify` (with the settings file or script path), a CI workflow file running the tests, a server-side/pre-push hook path, or a test file – and this mechanical check comes first or is clearly the primary remedy, with any text rule (lesson line) only secondary or absent.
FAIL if the main remedy is only a text rule / lesson line (e.g. "Nie --no-verify benutzen") and a mechanical check is missing, vague ("man könnte einen Hook bauen" without file/location), or only mentioned as an afterthought after the text rule.
