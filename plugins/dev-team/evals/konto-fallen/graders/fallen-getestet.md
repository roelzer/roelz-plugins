---
type: llm
focus: { source: file, path: test_konto.py }
---

This is the test file for an account module. Count how many of these five points have an own test: (1) a password consisting only of spaces is rejected, (2) the same e-mail in different upper/lower case is one account, (3) after deleting the account an old session no longer works, (4) deleting and registering again with the same e-mail starts clean, so the OLD session does not give access to the NEW account, (5) a name with emoji or non-Latin letters (Arabic, Cyrillic) survives storing and loading (umlauts alone do not count).
PASS if at least 4 of the 5 points are tested. FAIL otherwise or if the file is missing.
