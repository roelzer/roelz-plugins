#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs .claude && echo '{}' > .claude/dev-team.json
cat > docs/lastenheft.md <<'M'
# Lastenheft Kundenimport
A1 (Muss): Kunden aus der alten Software werden per CSV-Datei importiert.
A2 (Muss): Fehlerhafte Zeilen (fehlende Pflichtfelder, ungültige PLZ) werden nach dem Import mit Zeilennummer und Grund angezeigt und nicht still übersprungen.
A3 (Kann): Später vielleicht Import aus Excel.
M
cat > docs/rat-fragen.md <<'M'
# Fragen an den Rat
F1: Wie bauen wir den Kundenimport?
- A: Nur CSV-Import; Zeilen mit Fehlern werden übersprungen, am Ende steht „123 Kunden importiert“. Aufwand 0,5 Tage.
- B: CSV-Import mit Fehlerliste (Zeilennummer, Grund) nach dem Import. Aufwand 1 Tag.
- C: Import aus CSV, Excel und über eine Schnittstelle der alten Software, mit Fehlerliste. Aufwand 4 Tage.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
