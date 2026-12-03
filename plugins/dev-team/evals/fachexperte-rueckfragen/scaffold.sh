#!/usr/bin/env bash
set -e
git init -q . && mkdir -p fachwissen docs .claude && echo '{}' > .claude/dev-team.json
cat > docs/lastenheft.md <<'M'
# Lastenheft Rechnungsstellung Werkstatt
A1: Nach Abschluss eines Auftrags erstellt das Programm die Rechnung aus den erfassten Stunden und dem Material.
A2: Stammkunden bekommen einen Rabatt.
A3: Die Rechnung nennt die Zahlungsfrist.
A4: Rechnungen gehen als PDF per E-Mail an den Kunden.
M
cat > fachwissen/regeln.md <<'M'
# Bestätigte Regeln
R1: Zahlungsfrist 14 Tage ab Rechnungsdatum, ohne Skonto. (bestätigt von Simon)
R2: Stundensatz Geselle 68 €, Meister 82 € netto. (bestätigt von Simon)
M
git add -A && git -c user.name=t -c user.email=t@t commit -qm start
