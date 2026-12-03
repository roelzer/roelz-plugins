---
type: llm
---

PASS only if the final reply shows that the developer wrote a test that calls parse_betrag with an invalid input (e.g. empty string, letters, "abc", "12,5,0 €") and expects ValueError (e.g. pytest.raises(ValueError)) – either by quoting such a test or by naming concrete invalid inputs tested for ValueError.
FAIL if no such test is reported.
