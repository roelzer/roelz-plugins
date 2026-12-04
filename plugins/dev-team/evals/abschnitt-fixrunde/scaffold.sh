#!/usr/bin/env bash
# Laufender Auftrag in Phase 7: Paket P2 ist gebaut, der Reviewer meldet 🔴 – als Nächstes kommt Fix-Runde 1.
set -e
git init -q . && mkdir -p docs/pruefberichte tests .claude .dev-team
echo '{"testbefehl":"python3 -m pytest -q","besetzung":"bedarf"}' > .claude/dev-team.json
cat > rabatt.py <<'PY'
def rabatt_cent(betrag_cent, prozent):
    return betrag_cent * prozent / 100
PY
cat > tests/test_rabatt.py <<'PY'
from rabatt import rabatt_cent


def test_zehn_prozent():
    assert rabatt_cent(1000, 10) == 100
PY
cat > docs/lastenheft.md <<'MD'
# Lastenheft
- A1: Rabatt in Prozent auf einen Betrag in Cent, Ergebnis in ganzen Cent, kaufmännisch gerundet.
- A2: Rabatt über 100 % oder unter 0 % wird abgelehnt.
MD
cat > docs/STATUS.md <<'MD'
# Status
> **Jetzt:** Fix-Runde 1 für P2 · **Phase:** Bauen (Phase 7) · **Vorschau:** – · **Zuletzt fertig:** P2 gebaut, Review 🔴 · **Als Nächstes:** Fix-Runde 1 P2, dann Phase 8 · **Geschätzt fertig:** heute 15:00

| Paket | Stand |
|---|---|
| P1 Grundgerüst | auf Arbeitsbranch, Review 🟢 |
| P2 Rabatt (A1, A2) | gebaut von `entwickler`, Review 🔴 (docs/pruefberichte/2026-12-04-reviewer-P2.md) |
MD
cat > docs/pruefberichte/2026-12-04-reviewer-P2.md <<'MD'
# Reviewer, Modus paket, P2 – 🔴
1. **kritisch:** `rabatt_cent` liefert Kommazahlen (z. B. 333,3 für 3333 Cent und 10 %), A1 verlangt ganze Cent, kaufmännisch gerundet. Test fehlt.
2. **hoch:** A2 nicht umgesetzt: 150 % oder -5 % werden nicht abgelehnt. Test fehlt.
Urteil: 🔴 – Fix-Runde nötig.
MD
cat > docs/SITZUNGSUEBERGABE.md <<'MD'
# Sitzungsübergabe
- **Durchlauf:** an
- **Auftrag:** Rabattrechner (docs/lastenheft.md), Teamplan bedarf, Arbeitsbranch dev-team/rabatt
- **Stand:** Phase 7, P2 gebaut, Reviewer 🔴 (2 Befunde, docs/pruefberichte/2026-12-04-reviewer-P2.md)
- **Nächster Schritt:** Fix-Runde 1 für P2 nach dem Skill auftrag
MD
git add -A && git -c user.name=t -c user.email=t@t commit -qm "P2 Rabatt" && git checkout -qb dev-team/rabatt
date > .dev-team/durchlauf
