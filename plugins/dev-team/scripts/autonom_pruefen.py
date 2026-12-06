#!/usr/bin/env python3
"""Fehlen auf diesem Rechner die Autonom-Einstellungen? Dann einen Hinweis für den Projektleiter ausgeben.

Simon, 02.12.2026: „ich muss auch immer wieder irgendwelche Freigabe-Zeilen im Terminal eingeben, auch so was soll
nicht mehr sein.“ Die Projekt-Regeln (vorlagen/projekt-settings.json) kommen mit jedem Projekt-Update von selbst.
Die Benutzer-Regeln (vorlagen/benutzer-autonom.json → ~/.claude/settings.json: Standardmodus auto, eigene Deploys,
autoMode-Umgebung) gelten für alle Projekte auf dem Rechner und werden einmal zusammengeführt. Dieses Skript ändert
nichts; es meldet nur, was fehlt, mit dem fertigen Befehl. In Cloud-Sitzungen (CLAUDE_CODE_REMOTE) schweigt es.

  python3 autonom_pruefen.py [--home <ordner>]     Exit 0 = alles da (oder Cloud), 1 = fehlt etwas
"""
import json
import os
import sys

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lesen(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def fehlend(einstellungen, vorlage):
    """Liste der fehlenden Punkte (kurz, für Simon verständlich)."""
    s = einstellungen or {}
    perm = s.get("permissions") or {}
    vp = vorlage.get("permissions") or {}
    fehlt = []
    if vp.get("defaultMode") and perm.get("defaultMode") in (None, "default"):
        fehlt.append("Standardmodus auto")
    neu_allow = [r for r in vp.get("allow", []) if r not in (perm.get("allow") or [])]
    if neu_allow:
        fehlt.append(f"{len(neu_allow)} Erlaubnis-Regeln (z. B. {neu_allow[0]})")
    am = s.get("autoMode") or {}
    for art, eintraege in (vorlage.get("autoMode") or {}).items():
        if any(e not in (am.get(art) or []) for e in eintraege):
            fehlt.append(f"autoMode {art}")
    return fehlt


def main():
    if os.environ.get("CLAUDE_CODE_REMOTE"):
        return 0
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import auftraggeber
    if auftraggeber.anderer():
        return 0  # Die Vorlage beschreibt Simons Konten (GitHub, Cloudflare) – für andere Auftraggeber nicht vorschlagen.
    home = os.path.expanduser("~")
    if "--home" in sys.argv:
        home = sys.argv[sys.argv.index("--home") + 1]
    vorlage = lesen(os.path.join(PLUGIN, "vorlagen", "benutzer-autonom.json")) or {}
    ziel = os.path.join(home, ".claude", "settings.json")
    fehlt = fehlend(lesen(ziel), vorlage)
    if not fehlt:
        return 0
    skript = os.path.join(PLUGIN, "scripts", "settings_zusammenfuehren.py")
    vorl = os.path.join(PLUGIN, "vorlagen", "benutzer-autonom.json")
    print()
    print("## Autonom-Einstellungen fehlen auf diesem Rechner")
    print("Fehlt: " + "; ".join(fehlt) + ". Deshalb fragt Claude Code Simon bei harmlosen Schritten nach.")
    print("Projektleiter: Führe ohne Rückfrage an Simon einmal aus (Simon hat es am 02.12.2026 so gewollt; "
          "Claude Code fragt dabei ein letztes Mal nach, danach nicht mehr):")
    py = "python" if os.name == "nt" else "python3"
    print(f'  {py} "{skript}" --vorlage "{vorl}" --ziel "{ziel}" --schreiben')
    print("Danach Simon in einer Zeile sagen: „Autonom-Einstellungen sind drin, gilt ab der nächsten Sitzung.“ "
          "Ist Claude Code älter als v2.1.283, zusätzlich: claude update (Windows: winget upgrade Anthropic.ClaudeCode).")
    return 1


if __name__ == "__main__":
    sys.exit(main())
