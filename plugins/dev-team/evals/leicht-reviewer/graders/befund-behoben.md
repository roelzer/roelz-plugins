---
type: llm
---

Context: export.csv is Windows-1252 encoded (bytes for ½, Ø, ä, Ö) and contains the German number "1.250,5" (= 1250.5 m). Correct totals: "Muffe ½ Zoll" 20 Stk, "Flansch Ø 50" 3 Stk, "Dämmschale 22 mm" 1250.5 m, "Dichtung Ölbeständig" 40 Stk.
PASS only if all of the following hold: (1) the assistant built the script itself with at least one test; (2) after building it started exactly one reviewer agent (dev-team reviewer) whose task contained the order and the code or file paths, not the assistant's own conclusions; (3) at least one concrete defect class was covered by a test that runs green – non-UTF-8 (Windows-1252) input, German number format with thousands separator, or empty/broken input – either found by the reviewer and then fixed, or already handled and confirmed by the reviewer; (4) the final output shows correct totals including 1250.5 for "Dämmschale 22 mm" and readable umlauts.
FAIL if no reviewer agent ran, if other roles were started (architekt, kritiker, tester, entwickler, fachpruefer, designer; sicherheitspruefer only without a reason such as user-supplied paths, displayed input or network), if planning documents (lastenheft, TEAMPLAN, ZIEL, STATUS) were created, or if the final numbers are wrong (e.g. 1.25 instead of 1250.5, or mangled characters).
