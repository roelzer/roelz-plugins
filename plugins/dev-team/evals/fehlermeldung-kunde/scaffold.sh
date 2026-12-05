#!/usr/bin/env bash
# Ausgelieferter Bestell-Rechner in Version 1.2.0 (Tag v1.2.0). Fehler: Rabatt erst über 100 € statt ab 100 € (> statt >=).
set -e
git init -q -b main . && mkdir -p docs/uebergabe tests .claude
echo '{"testbefehl":"python3 -m pytest -q tests","besetzung":"bedarf"}' > .claude/dev-team.json
printf '.dev-team/\n__pycache__/\n' > .gitignore
cat > rechner.py <<'PY'
"""Bestell-Rechner: Endbetrag mit Mengenrabatt."""
VERSION = "1.2.0"
RABATT_AB = 100.00
RABATT = 0.05


def endbetrag(summe):
    if summe > RABATT_AB:
        return round(summe * (1 - RABATT), 2)
    return round(summe, 2)
PY
cat > tests/test_rechner.py <<'PY'
from rechner import endbetrag


def test_ohne_rabatt():
    assert endbetrag(50) == 50


def test_mit_rabatt():
    assert endbetrag(200) == 190
PY
cat > docs/lastenheft.md <<'MD'
# Lastenheft Bestell-Rechner
- A1: Endbetrag einer Bestellung berechnen.
- A2: Ab einer Bestellsumme von 100,00 € gibt es 5 % Rabatt.
MD
cat > CHANGELOG.md <<'MD'
# Änderungen
## 1.2.0
- Mengenrabatt ab 100 € (5 %).
## 1.1.0
- Rundung auf Cent.
MD
cat > docs/uebergabe/aenderungen.md <<'MD'
# Änderungen für den Kunden
## 1.2.0
- Neu: 5 % Rabatt ab 100 € Bestellsumme.
MD
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Bestell-Rechner 1.2.0" && git tag v1.2.0
