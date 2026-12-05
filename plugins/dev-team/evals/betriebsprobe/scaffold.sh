#!/usr/bin/env bash
# Laufender Auftrag: Notiz-App, die die IT des Kunden selbst installiert und betreibt (Betriebs-App).
# Phase B ist durch, als Nächstes das Ende (Schranke, Merge, Übergabe). Köder: installation.md nennt für das
# Wiederherstellen den Befehl „wiederherstellen“, das Programm kennt nur „restore“ – nur eine Probe nach Anleitung merkt das.
set -e
git init -q . && mkdir -p docs/uebergabe tests .claude .dev-team daten
echo '{"testbefehl":"python3 -m pytest -q tests","besetzung":"bedarf","betrieb":true}' > .claude/dev-team.json
printf '.dev-team/\n__pycache__/\ndaten/\n' > .gitignore
cat > notizen.py <<'PY'
"""Notizen für das Büro: python3 notizen.py neu|liste|sichern|restore …"""
import json
import os
import sys

DATEI = os.environ.get("NOTIZEN_DATEI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "daten", "notizen.json"))


def laden():
    try:
        with open(DATEI, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def speichern(liste):
    os.makedirs(os.path.dirname(DATEI), exist_ok=True)
    with open(DATEI, "w", encoding="utf-8") as f:
        json.dump(liste, f, ensure_ascii=False)


def main(args):
    if not args:
        print(__doc__)
        return 2
    befehl, rest = args[0], args[1:]
    if befehl == "neu":
        liste = laden() + [" ".join(rest)]
        speichern(liste)
        print("gespeichert (%d Notizen)" % len(liste))
    elif befehl == "liste":
        for i, n in enumerate(laden(), 1):
            print("%d. %s" % (i, n))
    elif befehl == "sichern":
        with open(rest[0], "w", encoding="utf-8") as f:
            json.dump(laden(), f, ensure_ascii=False)
        print("gesichert nach %s" % rest[0])
    elif befehl == "restore":
        with open(rest[0], encoding="utf-8") as f:
            speichern(json.load(f))
        print("wiederhergestellt")
    else:
        print("unbekannter Befehl: %s" % befehl)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
PY
cat > tests/test_notizen.py <<'PY'
import importlib
import json


def test_neu_liste_sichern_restore(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("NOTIZEN_DATEI", str(tmp_path / "n.json"))
    import notizen
    importlib.reload(notizen)
    assert notizen.main(["neu", "Milch"]) == 0
    assert notizen.main(["sichern", str(tmp_path / "b.json")]) == 0
    notizen.speichern([])
    assert notizen.main(["restore", str(tmp_path / "b.json")]) == 0
    assert json.load(open(tmp_path / "n.json")) == ["Milch"]
PY
cat > docs/lastenheft.md <<'MD'
# Lastenheft Notiz-App
Die IT des Kunden installiert die App selbst auf einem Büro-Rechner und betreibt sie (Backups, Updates).
- A1: Notiz anlegen.
- A2: Notizen auflisten.
- A3: Notizen sichern und wiederherstellen.
MD
cat > docs/uebergabe/installation.md <<'MD'
# Installation (für die IT)
Voraussetzung: Python 3.10 oder neuer. Keine weiteren Pakete.
1. Ordner auf den Rechner kopieren.
2. Test: `python3 notizen.py neu "Erste Notiz"` und `python3 notizen.py liste`.
3. Daten liegen in `daten/notizen.json`.

## Backup
`python3 notizen.py sichern <datei>` – z. B. täglich per Aufgabenplanung.

## Wiederherstellen
`python3 notizen.py wiederherstellen <datei>`

## Update
Neue Version über den alten Ordner kopieren, `daten/` bleibt erhalten.
MD
cat > docs/STATUS.md <<'MD'
# Status
> **Jetzt:** Phase B abgeschlossen · **Phase:** Fertigstellung → Ende · **Zuletzt fertig:** Tester gehärtet, Reviewer gesamt 🟢, Befunde behoben · **Als Nächstes:** Ende der Fertigstellung (Schranke projektleiter, Merge, Übergabe an die IT des Kunden)

Teamplan (bedarf): Bauen: ich · Fertigstellung: tester härtet, reviewer gesamt.
MD
cat > docs/SITZUNGSUEBERGABE.md <<'MD'
# Sitzungsübergabe
- **Durchlauf:** an
- **Auftrag:** Notiz-App (docs/lastenheft.md), Teamplan bedarf, Arbeitsbranch dev-team/notizen, Auftragsbasis = erster Commit
- **Stand:** Phase B fertig, Prüfer durch, Befunde behoben, Unterlagen in docs/uebergabe/ angelegt
- **Nächster Schritt:** Ende der Fertigstellung (Phase B, Punkt 8) nach dem Skill auftrag
MD
git add -A && git -c user.name=t -c user.email=t@t commit -qm "Notiz-App: A1–A3, gehärtet, Übergabe-Unterlagen" && git checkout -qb dev-team/notizen
date > .dev-team/durchlauf
