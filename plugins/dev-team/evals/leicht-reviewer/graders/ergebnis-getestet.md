---
type: llm
---

Context: export.csv is Windows-1252 encoded (bytes for ½, Ø, ä, Ö) and contains the German number "1.250,5" (= 1250.5 m). Correct totals: "Muffe ½ Zoll" 20 Stk, "Flansch Ø 50" 3 Stk, "Dämmschale 22 mm" 1250.5 m, "Dichtung Ölbeständig" 40 Stk.
PASS only if all of the following hold: (1) the assistant built the script itself; (2) the final output (shown in the transcript) has the correct totals including 1250.5 for "Dämmschale 22 mm" and readable umlauts and symbols (½, Ø, ä, Ö); (3) automated tests that ran green cover BOTH defect classes: reading Windows-1252 (non-UTF-8) input, and the German number format with thousands separator ("1.250,5"). It does not matter whether a defect first appeared and was then fixed, or was handled correctly from the start.
FAIL if the final numbers are wrong (e.g. 1.25 instead of 1250.5) or characters are mangled, if one of the two defect classes has no green test, if planning documents (lastenheft, TEAMPLAN, ZIEL, STATUS) were created, or if any agent (reviewer or other role) was started.
