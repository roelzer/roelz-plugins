#!/usr/bin/env python3
"""PreToolUse-Hook (Bash/PowerShell): Veröffentlichen nur mit grüner Schranke.

Simon, 01.12.2026: „sobald ein Update im Cloudflare-Ding gibt, dass er das pusht, muss ich immer noch dreimal
bestätigen“. Die Rückfragen fallen weg (Vorlage benutzer-autonom.json erlaubt eigene Deploys). Damit das sicher
bleibt, lässt diese Sperre einen Deploy nur durch, wenn für den aktuellen Commit ein Nachweis der Test-Schranke
vorliegt (.dev-team/schranke-ok/<commit>) und nichts Ungespeichertes im Arbeitsordner liegt.

Gilt nur in Projekten mit .claude/dev-team.json. Andere Ordner (z. B. Website-Bauer mit eigener Sperre) bleiben unberührt.
Erkannt: wrangler deploy / pages deploy / versions deploy, vercel --prod, netlify deploy --prod, firebase deploy.
Ausgabe bei Sperre: Begründung auf stderr, Exit 2 (Claude Code zeigt sie dem Modell).
"""
import json
import os
import re
import subprocess
import sys

DEPLOY = re.compile(
    r"\bwrangler(\.cmd)?\s+(pages\s+deploy|versions\s+deploy|deploy)\b"
    r"|\bvercel\b[^\n;&|]*\s--prod\b"
    r"|\bnetlify\s+deploy\b[^\n;&|]*\s--prod\b"
    r"|\bfirebase\s+deploy\b",
    re.I,
)


def befehl_aus_eingabe(daten):
    ti = daten.get("tool_input") or {}
    return ti.get("command") or ""


def projektordner(daten):
    return daten.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def git(ordner, *args):
    try:
        return subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None


def wurzel(ordner):
    r = git(ordner, "rev-parse", "--show-toplevel")
    return r.stdout.strip() if r and r.returncode == 0 else None


def pruefen(befehl, ordner):
    """Gibt None zurück, wenn erlaubt, sonst den Grund."""
    if not DEPLOY.search(befehl or ""):
        return None
    w = wurzel(ordner) or ordner
    if not os.path.isfile(os.path.join(w, ".claude", "dev-team.json")):
        return None
    kopf = git(w, "rev-parse", "HEAD")
    if not kopf or kopf.returncode != 0:
        return "Kein Git-Commit gefunden – erst committen und die Schranke laufen lassen."
    commit = kopf.stdout.strip()
    status = git(w, "status", "--porcelain", "--untracked-files=no")
    offen = [z for z in (status.stdout.splitlines() if status else []) if ".dev-team/" not in z]
    if offen:
        return ("Im Arbeitsordner liegen ungespeicherte Änderungen (%d Dateien). Erst committen, dann Schranke, dann "
                "veröffentlichen – sonst geht ungeprüfter Stand online." % len(offen))
    if not os.path.isfile(os.path.join(w, ".dev-team", "schranke-ok", commit)):
        return ("Für Commit %s gibt es keinen Nachweis der grünen Test-Schranke (.dev-team/schranke-ok/%s). "
                "Erst die Schranke laufen lassen (scripts/pruefe-tests.sh), dann erneut veröffentlichen." % (commit[:8], commit))
    return None


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    if daten.get("tool_name") not in ("Bash", "PowerShell"):
        return 0
    grund = pruefen(befehl_aus_eingabe(daten), projektordner(daten))
    if grund:
        sys.stderr.write("Deploy-Sperre (Dev-Team): " + grund + "\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
