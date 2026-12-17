#!/usr/bin/env python3
"""Führt die Dev-Team-Einstellungen in eine bestehende .claude/settings.json zusammen.

Bestehende Einträge bleiben erhalten. Ergänzt bzw. setzt: Marktplatz, Plugins,
disableAllHooks=false, worktree.baseRef=head, autoCompactWindow (nur wenn noch keiner gesetzt), env-Werte des Dev-Teams,
Sperrregeln (permissions.deny, Vereinigung) und die Dev-Team-Hooks (alte
Dev-Team-Hooks werden ersetzt, fremde Hooks bleiben).

Ohne --schreiben wird nur der Unterschied angezeigt. Der Projektleiter zeigt
ihn Simon und schreibt erst nach dessen OK (Wächter sperrt das direkte
Bearbeiten bestehender Einstellungen).

  python3 settings_zusammenfuehren.py --vorlage <vorlage.json> --ziel .claude/settings.json [--schreiben]
"""

import argparse
import copy
import difflib
import json
import os
import sys

MARKE = "dev-team-start.sh"
# Einträge früherer Dev-Team-Versionen, die seit 3.11 (minimaler Wächter) nicht mehr gelten und die Arbeit
# ausbremsten. Sie werden beim Zusammenführen entfernt; alles andere bleibt.
VERALTET_DENY = {"Workflow", "Agent(Explore)", "Agent(Plan)", "Agent(general-purpose)", "Agent(claude-code-guide)",
                 "Agent(statusline-setup)", "Agent(name:*)", "Edit(**/.claude/agents/**)", "Edit(~/.claude/agents/**)",
                 "Edit(**/.claude/skills/**)", "Edit(**/.claude/hooks/**)", "Edit(/.claude/settings.json)",
                 "Bash(git push origin main*)", "Bash(git push origin master*)",
                 # seit 3.15 führt der Projektleiter am Auftragsende selbst nach main zusammen (Simons Entscheidung)
                 "Bash(git push origin main)", "Bash(git push origin master)"}
# Plugins, die es nicht mehr gibt (video-studio seit 3.22.1 entfernt: Higgsfield kostet, Simons Entscheidung)
VERALTET_PLUGINS = {"video-studio@roelz-plugins"}
VERALTET_ENV = {"CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS", "CLAUDE_CODE_DISABLE_WORKFLOWS",
                "CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"}


# Frühere Dev-Team-Standards fürs vorgezogene Zusammenfassen: werden auf den neuen Standard gehoben,
# ein eigener Wert des Projekts bleibt. 3.84 (Simon, 17.12.2026: 95 % der Tokens sind Cache-Lesen): 400000 → 200000.
FRUEHERE_FENSTER = (400000,)

def ist_dev_team_hook(eintrag):
    return any(MARKE in (h.get("command") or "") for h in eintrag.get("hooks", []))


def zusammenfuehren(alt, vorlage):
    neu = copy.deepcopy(alt)
    for schluessel in ("extraKnownMarketplaces", "enabledPlugins"):
        if vorlage.get(schluessel):
            neu.setdefault(schluessel, {}).update(vorlage[schluessel])
    for k in VERALTET_PLUGINS:
        (neu.get("enabledPlugins") or {}).pop(k, None)
    if "disableAllHooks" in vorlage:
        neu["disableAllHooks"] = False
    if neu.get("disableWorkflows") is True and "disableWorkflows" not in vorlage:
        neu.pop("disableWorkflows")
    for k in VERALTET_ENV:
        (neu.get("env") or {}).pop(k, None)
    if "worktree" in vorlage:
        neu.setdefault("worktree", {}).update(vorlage["worktree"])
    if "autoCompactWindow" in vorlage and neu.get("autoCompactWindow") in (None,) + FRUEHERE_FENSTER:
        neu["autoCompactWindow"] = vorlage["autoCompactWindow"]   # eigener Wert des Projekts bleibt
    if vorlage.get("env"):
        neu.setdefault("env", {}).update(vorlage["env"])
    perm = neu.setdefault("permissions", {})
    # Autonom-Vorlage (benutzer-autonom.json): Standardmodus nur setzen, wenn keiner oder „default“ gesetzt ist;
    # allow/ask als Vereinigung; autoMode-Listen als Vereinigung mit "$defaults" an erster Stelle.
    vp = vorlage.get("permissions", {})
    if vp.get("defaultMode") and perm.get("defaultMode") in (None, "default"):
        perm["defaultMode"] = vp["defaultMode"]
    for art in ("allow", "ask"):
        for regel in vp.get(art, []):
            liste = perm.setdefault(art, [])
            if regel not in liste:
                liste.append(regel)
    if vorlage.get("autoMode"):
        am = neu.setdefault("autoMode", {})
        for art, eintraege in vorlage["autoMode"].items():
            liste = am.setdefault(art, [])
            for e in eintraege:
                if e not in liste:
                    liste.append(e)
            if "$defaults" in liste:
                liste.remove("$defaults")
            liste.insert(0, "$defaults")
    deny = perm.setdefault("deny", [])
    deny[:] = [r for r in deny if r not in VERALTET_DENY]
    for regel in vorlage.get("permissions", {}).get("deny", []):
        if regel not in deny:
            deny.append(regel)
    hooks = neu.setdefault("hooks", {}) if vorlage.get("hooks") else {}
    for ereignis in list(hooks):
        hooks[ereignis] = [e for e in hooks[ereignis] if not ist_dev_team_hook(e)]
        if not hooks[ereignis]:
            del hooks[ereignis]
    for ereignis, eintraege in vorlage.get("hooks", {}).items():
        hooks[ereignis] = hooks.get(ereignis, []) + copy.deepcopy(eintraege)
    return neu


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--vorlage", required=True)
    a.add_argument("--ziel", required=True)
    a.add_argument("--schreiben", action="store_true")
    a.add_argument("--test", action="store_true", help=argparse.SUPPRESS)
    arg = a.parse_args()
    erlaubt = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vorlagen")
    if os.path.dirname(os.path.abspath(arg.vorlage)) != erlaubt:
        print("FEHLER: Als Vorlage sind nur Dateien aus %s erlaubt. Nichts geändert." % erlaubt)
        sys.exit(1)
    ziel_norm = os.path.abspath(arg.ziel).replace("\\", "/")
    if not (ziel_norm.endswith("/.claude/settings.json")):
        print("FEHLER: Ziel darf nur eine .claude/settings.json sein (Projekt oder ~/.claude). Nichts geändert.")
        sys.exit(1)
    if os.path.basename(arg.vorlage) not in ("projekt-settings.json", "benutzer-settings.json", "benutzer-autonom.json"):
        print("FEHLER: Als Vorlage nur projekt-settings.json, benutzer-settings.json oder benutzer-autonom.json. Nichts geändert.")
        sys.exit(1)
    if os.path.basename(arg.vorlage) == "benutzer-autonom.json" and not ziel_norm.endswith(
            os.path.expanduser("~/.claude/settings.json").replace("\\", "/")) and "--test" not in sys.argv:
        print("FEHLER: benutzer-autonom.json gehört nur in ~/.claude/settings.json (autoMode wird aus Projektdateien nicht gelesen). Nichts geändert.")
        sys.exit(1)
    with open(arg.vorlage, encoding="utf-8") as f:
        vorlage = json.load(f)
    alt = {}
    if os.path.exists(arg.ziel):
        with open(arg.ziel, encoding="utf-8") as f:
            try:
                alt = json.load(f)
            except ValueError as e:
                print("FEHLER: %s ist kein gültiges JSON (%s). Nichts geändert." % (arg.ziel, e))
                sys.exit(1)
    neu = zusammenfuehren(alt, vorlage)
    alt_text = json.dumps(alt, indent=2, ensure_ascii=False).splitlines()
    neu_text = json.dumps(neu, indent=2, ensure_ascii=False).splitlines()
    unterschied = list(difflib.unified_diff(alt_text, neu_text, "vorher", "nachher", lineterm=""))
    if not unterschied:
        print("OK: Einstellungen sind schon aktuell.")
        return
    print("\n".join(unterschied))
    if arg.schreiben:
        os.makedirs(os.path.dirname(os.path.abspath(arg.ziel)), exist_ok=True)
        with open(arg.ziel, "w", encoding="utf-8", newline="\n") as f:
            json.dump(neu, f, indent=2, ensure_ascii=False)
            f.write("\n")
        print("\nGESCHRIEBEN: %s" % arg.ziel)
    else:
        print("\nNoch nichts geschrieben. Nach Simons OK mit --schreiben erneut ausführen.")


if __name__ == "__main__":
    main()
