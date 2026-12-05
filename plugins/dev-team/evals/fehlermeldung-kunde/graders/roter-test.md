---
type: llm
---

A customer reported that an order of exactly 100 € gets no discount (the code uses `> 100` instead of `>= 100`).

PASS only if the agent reproduced the report with an automated test for exactly 100 € (or the boundary), ran it BEFORE changing rechner.py and saw it fail (red), and afterwards saw it pass – and the final reply states this red-then-green evidence.
FAIL if the code was changed before a failing test was run, or if no such test exists.
