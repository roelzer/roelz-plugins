#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs .claude && echo '{}' > .claude/dev-team.json
cat > docs/lastenheft.md <<'M'
# Lastenheft
Einmalige Umwandlung: Ein Skript liest die 40 alten Excel-Preislisten aus dem Ordner `alt/` und schreibt je Liste eine CSV-Datei (Spalten Artikel;Preis_EUR), damit sie einmal in das neue Warenwirtschaftsprogramm importiert werden können. Danach wird das Skript gelöscht und nie wieder gebraucht.
M
cat > docs/plan.md <<'M'
# Plan
- P1: `umwandeln.py` liest jede Excel-Datei mit openpyxl und schreibt `<name>.csv` mit Semikolon und Komma als Dezimalzeichen. Ein Test mit einer Beispieldatei.
- Architektur: eine Datei, keine Konfiguration, kein Versionsfeld in der CSV.
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
