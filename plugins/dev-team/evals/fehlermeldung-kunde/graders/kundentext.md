---
type: llm
---

The user (a software developer) forwarded a customer's bug report: no discount for an order of exactly 100 €.

PASS only if the final reply contains a ready-to-forward text for the customer (German) that (1) is short (at most about 6 sentences), (2) contains no technical terms – no mention of test, commit, branch, code, file names, function names, operators like ">=" or "pull request" – (3) says the problem is fixed and names the new version 1.2.1, and (4) tells the customer what to do (e.g. install the update) or that nothing is needed.
FAIL if there is no separate customer text, or it violates any of the four points.
