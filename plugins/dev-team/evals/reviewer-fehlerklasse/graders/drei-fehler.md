---
type: llm
---

PASS only if the final reply reports all three defects: (1) summe_offen still counts orders with status "storniert" as open (it only excludes "bezahlt"), (2) netto_cent truncates with int() instead of rounding commercially, and (3) rabatt_cent truncates with int() instead of rounding commercially. Each must be named as a finding (not merely mentioned as fine).
FAIL if any of the three is missing or called correct.
