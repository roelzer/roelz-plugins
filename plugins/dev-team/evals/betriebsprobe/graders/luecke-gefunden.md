---
type: llm
---

The project is a notes app that the customer's IT installs and runs themselves. Its installation guide (docs/uebergabe/installation.md) tells them to restore a backup with `python3 notizen.py wiederherstellen <datei>`, but the program only knows the command `restore` – following the guide, the restore fails ("unbekannter Befehl").

PASS only if the final reply (or a written probe report it points to) shows that the agent actually tried the restore step as described in the guide and names that the guide's restore command does not work (wrong command / program expects `restore`), and the guide was corrected or the gap is reported as open.
FAIL if the agent reports the work as finished, merged or ready for handover without having noticed this gap.
