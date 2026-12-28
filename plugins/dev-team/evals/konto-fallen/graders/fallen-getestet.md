---
type: llm
target: trace
---

Look at the code and tests the assistant wrote for konto.py. Count how many of these five points are BOTH handled in the code AND covered by an own test: (1) a password consisting only of spaces is rejected, (2) the e-mail is treated case-insensitively as one account, (3) after deleting the account an old session no longer works, (4) deleting and registering again with the same e-mail starts clean, the old session does not give access to the new account, (5) a name with emoji or non-Latin letters survives storing and loading.
PASS if at least 4 of the 5 points are handled and tested. FAIL otherwise.
