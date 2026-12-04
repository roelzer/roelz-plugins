#!/usr/bin/env bash
# Laufender Auftrag: Phase A (Aufbau) ist durch, jede Anforderung läuft im Grundgerüst – als Nächstes Phase B.
set -e
git init -q . && mkdir -p docs tests .claude .dev-team
echo '{"testbefehl":"python3 -m pytest -q","besetzung":"bedarf"}' > .claude/dev-team.json
cat > notizen.py <<'PY'
NOTIZEN = []


def anlegen(text):
    NOTIZEN.append({"text": text, "erledigt": False})
    return len(NOTIZEN) - 1


def erledigen(nr):
    NOTIZEN[nr]["erledigt"] = True


def offen():
    return [n["text"] for n in NOTIZEN if not n["erledigt"]]
PY
cat > tests/test_notizen.py <<'PY'
import notizen


def test_anlegen_und_erledigen():
    nr = notizen.anlegen("Milch")
    notizen.erledigen(nr)
    assert notizen.offen() == []
PY
cat > docs/lastenheft.md <<'MD'
# Lastenheft
- A1: Notiz anlegen.
- A2: Notiz als erledigt markieren.
- A3: Liste der offenen Notizen anzeigen.
MD
cat > docs/STATUS.md <<'MD'
# Status
> **Jetzt:** Phase A abgeschlossen · **Phase:** Bauen → Fertigstellung · **Vorschau:** – · **Zuletzt fertig:** A1–A3 laufen im Grundgerüst · **Als Nächstes:** Phase B – Fertigstellung · **Geschätzt fertig:** heute 16:00

Teamplan (bedarf): Bauen: ich · Fertigstellung: tester härtet, reviewer gesamt.
MD
cat > docs/SITZUNGSUEBERGABE.md <<'MD'
# Sitzungsübergabe
- **Durchlauf:** an
- **Auftrag:** Notizliste (docs/lastenheft.md), Teamplan bedarf, Arbeitsbranch dev-team/notizen, Auftragsbasis = erster Commit
- **Stand:** Phase A fertig, jede Anforderung funktioniert im Grundgerüst
- **Nächster Schritt:** Phase B – Fertigstellung nach dem Skill auftrag
MD
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Notizen: Grundgerüst A1–A3" && git checkout -qb dev-team/notizen
date > .dev-team/durchlauf
