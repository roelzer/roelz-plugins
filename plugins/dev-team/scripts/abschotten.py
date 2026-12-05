#!/usr/bin/env python3
"""Wächter-Teil (seit 3.59): setzt Bash-Befehle von Entwickler und Tester in den Sandkasten scripts/abschotten.sh.

Aufruf aus waechter.sh, Hook-Eingabe auf stdin, optional ein Hinweistext als Argument. Ausgabe: JSON für Claude Code
mit `updatedInput` (der Befehl läuft dann als `bash <Plugin>/scripts/abschotten.sh <rolle> -- '<befehl>'`) und dem
Hinweis als `additionalContext`. Keine Entscheidung (kein permissionDecision): die Rechte gelten wie sonst.
Gesperrt wird hier nichts – das hat der Wächter vorher erledigt.
"""
import json
import os
import shlex
import sys

SKRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "abschotten.sh").replace("\\", "/")


def umschliessen(befehl, rolle):
    return "bash %s %s -- %s" % (shlex.quote(SKRIPT), rolle, shlex.quote(befehl))


def rolle_von(daten):
    rolle = (daten.get("agent_type") or "").split(":")[-1].lower()
    return rolle[len("dev-team-"):] if rolle.startswith("dev-team-") else rolle


def antwort(daten, hinweis=""):
    ausgabe = {"hookEventName": "PreToolUse"}
    ti = daten.get("tool_input") or {}
    rolle = rolle_von(daten)
    befehl = ti.get("command")
    if daten.get("tool_name") == "Bash" and rolle in ("entwickler", "tester") and isinstance(befehl, str) and befehl.strip():
        ausgabe["updatedInput"] = dict(ti, command=umschliessen(befehl, rolle))
    if hinweis:
        ausgabe["additionalContext"] = hinweis
    return ausgabe if len(ausgabe) > 1 else None


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    a = antwort(daten, sys.argv[1] if len(sys.argv) > 1 else "")
    if a:
        print(json.dumps({"hookSpecificOutput": a}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
