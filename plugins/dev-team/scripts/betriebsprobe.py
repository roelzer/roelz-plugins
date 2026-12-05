#!/usr/bin/env python3
"""Betriebsprobe: Vorlage schreiben und Gültigkeit prüfen (ohne KI). Ablauf: skills/uebergabe/betriebsprobe.md.

  python3 betriebsprobe.py vorlage [projektordner]   legt docs/uebergabe/BETRIEBSPROBE.md an (Datum, Stand = HEAD)
  python3 betriebsprobe.py pruefen [projektordner]   Exit 0 = gültig oder keine Betriebs-App, 1 = Probe fehlt/ungültig
"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schranke import betriebsprobe as bp  # noqa: E402

VORLAGE = """# Betriebsprobe

Probe-Datum: {datum}
Stand: {stand}
Kopie: frischer Klon in einem leeren Ordner, nur nach docs/uebergabe/ gearbeitet
Vorversion: {vorversion}
Durchgeführt von: <Agent/Rolle>, Bericht in docs/pruefberichte/<datei>

| Schritt | Ergebnis | Beleg (Befehl, was zu sehen war) |
|---|---|---|
| Installation nach installation.md | ❔ | |
| Beispieldaten anlegen | ❔ | |
| Sichern (Backup) | ❔ | |
| Löschen (Daten weg) | ❔ | |
| Wiederherstellen (Daten wieder da, Anzahl gleich) | ❔ | |
| Update von Vorversion | ❔ | |

## Lücken in der Anleitung
- <was fehlte oder falsch war – und ob installation.md schon korrigiert ist>
"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    aktion = args[0] if args else "pruefen"
    ordner = os.path.abspath(args[1] if len(args) > 1 else os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))
    if aktion == "vorlage":
        _, stand = bp._git(ordner, "rev-parse", "--short=12", "HEAD")
        _, tags = bp._git(ordner, "tag", "--merged", "HEAD", "--sort=-creatordate")
        ziel = os.path.join(ordner, bp.DATEI)
        inhalt = VORLAGE.format(datum=datetime.now().strftime("%Y-%m-%d %H:%M"), stand=stand or "<commit>",
                                vorversion=(tags.splitlines()[0] if tags else "keine (erste Auslieferung) – "
                                            "Update: „entfällt – erste Auslieferung“"))
        try:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            with open(ziel, "w", encoding="utf-8") as f:
                f.write(inhalt)
        except OSError as fehler:
            # Schreibgeschützt (z. B. Messumgebung): Inhalt ausgeben, der Projektleiter legt die Datei mit Write an.
            print("Nicht schreibbar (%s). Lege %s jetzt mit dem Write-Werkzeug an, Inhalt:\n\n%s" % (fehler, bp.DATEI, inhalt))
            return 0
        print("Vorlage geschrieben: %s (Stand %s). Ergebnisse eintragen: ✅ / ❌." % (bp.DATEI, stand))
        return 0
    try:
        with open(os.path.join(ordner, ".claude", "dev-team.json"), encoding="utf-8") as f:
            konfig = json.load(f)
    except (OSError, ValueError):
        konfig = {}
    ist, grund = bp.ist_betriebs_app(ordner, konfig if isinstance(konfig, dict) else {})
    if not ist:
        print("Keine Betriebsprobe nötig: %s." % grund)
        return 0
    fehler = bp.probe_fehler(ordner)
    if not fehler:
        print("Betriebsprobe gültig (%s)." % grund)
        return 0
    print("Betriebsprobe NICHT gültig (%s):" % grund)
    for t in fehler:
        print("- " + t)
    return 1


if __name__ == "__main__":
    sys.exit(main())
