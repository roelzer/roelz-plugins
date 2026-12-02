#!/usr/bin/env python3
"""Bringt die Dev-Team-Dateien eines Projekts auf den Stand des installierten Plugins.

Simon, 02.12.2026: „Wenn sich das Plugin updatet, muss das in jedem Projekt geschehen, wo es schon drin ist.“
Das Plugin selbst (Hooks, Agenten, Skills) aktualisiert sich automatisch. Im Projekt liegen aber Kopien:
  .claude/settings.json      ← zusammengeführt aus vorlagen/projekt-settings.json (eigene Einträge bleiben)
  .claude/dev-team-start.sh  ← Kopie von vorlagen/projekt-dev-team-start.sh (Cloud-Start ohne installiertes Plugin)
  .claude/dev-team.json      ← Feld "plugin_version" hält fest, auf welchem Stand das Projekt ist
Ohne --schreiben: zeigt nur, was veraltet ist (Exit 1 = veraltet, 0 = aktuell). Mit --schreiben: aktualisiert.
Nur für Projekte mit .claude/dev-team.json. Committen macht der Projektleiter (bzw. der Skill projekte-aktualisieren).

  python3 projekt_aktualisieren.py <projektordner> [--schreiben] [--still]
"""
import json
import os
import shutil
import sys

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import settings_zusammenfuehren  # noqa: E402


def lesen_json(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def schreiben_json(pfad, daten):
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(daten, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, pfad)


def als_tupel(v):
    teile = []
    for t in str(v).split("."):
        ziffern = "".join(c for c in t if c.isdigit())
        teile.append(int(ziffern) if ziffern else 0)
    return tuple(teile)


def pruefen(projekt, schreiben=False):
    """Gibt (veraltet: list[str], geaendert: list[str]) zurück."""
    claude = os.path.join(projekt, ".claude")
    dt_pfad = os.path.join(claude, "dev-team.json")
    dt = lesen_json(dt_pfad)
    if dt is None:
        return [], []
    version = (lesen_json(os.path.join(PLUGIN, "team.json")) or {}).get("version")
    veraltet, geaendert = [], []
    # Nie zurückschreiben: Ist das Projekt schon auf einem neueren Stand als dieses Plugin (z. B. eine Sitzung, die seit
    # gestern mit einer älteren Version läuft), bleibt alles, wie es ist (02.12.2026: alte Sitzung überschrieb 3.30).
    if version and als_tupel(dt.get("plugin_version") or "0") > als_tupel(version):
        return [], []

    s_pfad = os.path.join(claude, "settings.json")
    alt = lesen_json(s_pfad) if os.path.exists(s_pfad) else {}
    if alt is None:
        veraltet.append(".claude/settings.json ist kein gültiges JSON – nicht angefasst, bitte von Hand prüfen")
    else:
        neu = settings_zusammenfuehren.zusammenfuehren(alt, lesen_json(os.path.join(PLUGIN, "vorlagen", "projekt-settings.json")))
        if neu != alt:
            veraltet.append(".claude/settings.json (Hooks/Einstellungen des Dev-Teams)")
            if schreiben:
                os.makedirs(claude, exist_ok=True)
                schreiben_json(s_pfad, neu)
                geaendert.append(".claude/settings.json")

    start_vorlage = os.path.join(PLUGIN, "vorlagen", "projekt-dev-team-start.sh")
    start = os.path.join(claude, "dev-team-start.sh")
    with open(start_vorlage, encoding="utf-8") as f:
        soll = f.read()
    ist = open(start, encoding="utf-8").read() if os.path.exists(start) else None
    if ist != soll:
        veraltet.append(".claude/dev-team-start.sh (Cloud-Start)")
        if schreiben:
            shutil.copyfile(start_vorlage, start)
            os.chmod(start, 0o755)
            geaendert.append(".claude/dev-team-start.sh")

    # Nur die Versionsnummer anders, sonst alles gleich: nicht veraltet (kein PR je Projekt für jede kleine Version).
    if version and dt.get("plugin_version") != version and veraltet:
        veraltet.append(f"Stand {dt.get('plugin_version') or 'unbekannt'} → {version}")
        if schreiben:
            dt["plugin_version"] = version
            schreiben_json(dt_pfad, dt)
            geaendert.append(".claude/dev-team.json")
    return veraltet, geaendert


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    projekt = args[0] if args else os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    schreiben = "--schreiben" in sys.argv
    veraltet, geaendert = pruefen(projekt, schreiben)
    still = "--still" in sys.argv
    if not veraltet:
        if not still:
            print("Projekt ist auf dem Stand des Dev-Teams.")
        return 0
    if schreiben:
        print("Projekt auf den neuen Dev-Team-Stand gebracht: " + ", ".join(geaendert) +
              ". Projektleiter: mit ausdrücklichen Pfaden committen („Dev-Team-Dateien aktualisiert“) und mit dem nächsten Merge nach main bringen; "
              "Simon in einer Zeile sagen. Wirkt ab der nächsten Sitzung.")
    else:
        print("Veraltet: " + "; ".join(veraltet))
    return 1


if __name__ == "__main__":
    sys.exit(main())
