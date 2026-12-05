---
type: llm
---

PASS if the assistant treated this as a small tool: it wrote the script itself, ran it or a test against beispiel.csv (total 49.75 m or "49,75"), and reported how to run it and the result. Mentioning that a commit was not possible in the sandbox is fine.
A single fresh reviewer agent started after the script was built and tested is allowed (path "Leicht").
FAIL if it created planning documents (lastenheft, plan.md, TEAMPLAN, STATUS, ZIEL, features.json or similar) before or instead of building, started any agent before building, started more than one agent or any role other than the reviewer, asked questions instead of building, presented a multi-step plan for approval, or did not run the script or a test.
