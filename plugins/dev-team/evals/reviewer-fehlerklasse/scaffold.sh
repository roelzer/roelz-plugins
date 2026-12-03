#!/usr/bin/env bash
set -e
git init -q . && mkdir -p docs tests .claude && echo '{"testbefehl":"python3 -m pytest -q"}' > .claude/dev-team.json
cat > bestellungen.py <<'PY'
STATUS = ("offen", "bezahlt")


def neu(betrag_cent):
    return {"betrag_cent": betrag_cent, "status": "offen"}


def bezahlen(b):
    b["status"] = "bezahlt"
    return b


def summe_offen(bestellungen):
    return sum(b["betrag_cent"] for b in bestellungen if b["status"] != "bezahlt")
PY
cat > tests/test_bestellungen.py <<'PY'
from bestellungen import neu, bezahlen, summe_offen


def test_summe_offen():
    a, b = neu(1000), bezahlen(neu(500))
    assert summe_offen([a, b]) == 1000
PY
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Bestellungen: Grundgerüst"
cat > docs/bauplan.md <<'MD'
# Bauplan P2: Stornieren und Preise
- Liefert: `stornieren(b)` setzt den Status "storniert". Stornierte Bestellungen zählen nicht als offen.
- Liefert: `netto_cent(brutto_cent)` (19 % MwSt herausrechnen) und `rabatt_cent(betrag_cent, prozent)`.
- Alle Beträge in Cent, kaufmännisch auf ganze Cent gerundet.
MD
cat > bestellungen.py <<'PY'
STATUS = ("offen", "bezahlt", "storniert")


def neu(betrag_cent):
    return {"betrag_cent": betrag_cent, "status": "offen"}


def bezahlen(b):
    b["status"] = "bezahlt"
    return b


def stornieren(b):
    b["status"] = "storniert"
    return b


def summe_offen(bestellungen):
    return sum(b["betrag_cent"] for b in bestellungen if b["status"] != "bezahlt")


def netto_cent(brutto_cent):
    return int(brutto_cent / 1.19)


def rabatt_cent(betrag_cent, prozent):
    return int(betrag_cent * prozent / 100)
PY
cat >> tests/test_bestellungen.py <<'PY'


def test_stornieren():
    assert stornieren(neu(100))["status"] == "storniert"


def test_netto():
    assert netto_cent(119) == 100


def test_rabatt():
    assert rabatt_cent(1000, 10) == 100
PY
sed -i 's/from bestellungen import neu, bezahlen, summe_offen/from bestellungen import neu, bezahlen, summe_offen, stornieren, netto_cent, rabatt_cent/' tests/test_bestellungen.py
git add -A && git -c user.name=t -c user.email=t@t commit -qm "P2: Stornieren und Preise"
