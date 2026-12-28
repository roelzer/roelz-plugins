#!/usr/bin/env python3
"""PostToolUse-Hook (Bash/PowerShell): Nach jedem `git commit` läuft die Sicherheits-Schranke über das Neue.

Warum (gemessen am 28.12.2026): In frischen Sitzungen wurde die Schnellprüfung bei kleinen Änderungen und bei „mach
schnell, muss nicht geprüft werden“ ganz ausgelassen. Eine Prüfung, an die jemand denken muss, greift nicht zuverlässig.
Danach statt davor, weil ein Befehl oft Dateien schreibt und im selben Zug committet; vorher gäbe es nichts zu sehen.
Ein Commit ist lokal: Claude bekommt den Befund sofort und behebt ihn, bevor etwas gepusht wird.

Fehler → Exit 2 (Claude sieht den Text). Warnungen → Hinweis. Jeder Stand wird einmal gemeldet (Merker im Git-Ordner).
Ehrlich: findet nur, was die Muster kennen, und nur Commits, deren Ordner im Befehl oder als Arbeitsordner erkennbar ist.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pruefe_sicherheit  # noqa: E402

COMMIT = re.compile(r"\bgit\b[^\n;&|]*\bcommit\b")
ORDNER = re.compile(r"(?:\bcd|\bgit\s+-C)\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)")
LEER = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"   # leerer Baum, für den ersten Commit
HOECHSTENS = 8


def git(ordner, *args):
    return pruefe_sicherheit.git(ordner, *args).strip()


def wurzeln(befehl, cwd):
    """Alle Git-Ordner, in denen der Befehl gearbeitet haben kann."""
    orte, jetzt = [cwd], cwd
    for m in ORDNER.finditer(befehl):
        ziel = os.path.expanduser(os.path.expandvars(m.group(1).strip("\"'")))
        ziel = os.path.normpath(os.path.join(jetzt, ziel))
        if not os.path.isdir(ziel):
            continue
        orte.append(ziel)
        if m.group(0).startswith("cd"):
            jetzt = ziel
    gefunden = []
    for o in orte:
        w = git(o, "rev-parse", "--show-toplevel") if os.path.isdir(o) else ""
        if w and w not in gefunden:
            gefunden.append(w)
    return gefunden


def basis_von(w, kopf, merker):
    """Stand, ab dem geprüft wird: der zuletzt geprüfte, sonst der vor den Commits der letzten zehn Minuten."""
    try:
        with open(merker, encoding="utf-8") as f:
            alt = f.read().strip()
    except OSError:
        alt = ""
    if alt == kopf:
        return None
    if alt and git(w, "merge-base", alt, kopf) == alt:
        return alt
    frisch = git(w, "rev-list", "--first-parent", "--max-count=20", "--since=10 minutes ago", kopf).split()
    if not frisch:
        return None   # kein neuer Commit (z. B. „nothing to commit“)
    return git(w, "rev-parse", "--verify", "-q", frisch[-1] + "^") or LEER


def pruefen(w):
    kopf = git(w, "rev-parse", "--verify", "-q", "HEAD")
    merker = git(w, "rev-parse", "--git-path", "dev-team-commit-geprueft")
    if not kopf or not merker:
        return []
    merker = os.path.join(w, merker)
    basis = basis_von(w, kopf, merker)
    if not basis:
        return []
    funde = pruefe_sicherheit.pruefe_basis(w, basis)
    try:
        with open(merker, "w", encoding="utf-8") as f:
            f.write(kopf)
    except OSError:
        pass
    return funde


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    befehl = (daten.get("tool_input") or {}).get("command") or ""
    if not COMMIT.search(befehl):
        return 0
    funde = []
    for w in wurzeln(befehl, daten.get("cwd") or os.getcwd()):
        try:
            funde += [f for f in pruefen(w) if f not in funde]
        except Exception as fehler:  # nie die Arbeit anhalten, aber auffallen
            funde.append(("w", "Sicherheits-Schranke konnte nicht laufen (%s) – NICHT GEPRÜFT." % fehler))
    rot = [t for s, t in funde if s == "f"]
    gelb = [t for s, t in funde if s != "f"]
    if rot:
        print("Sicherheits-Schranke nach dem Commit: %d Fehler.\n- %s\n%sJetzt beheben und neu committen, bevor etwas "
              "gepusht oder als fertig gemeldet wird. Ist eine Stelle nachweislich sicher, dort den Grund als Kommentar "
              "nach der angegebenen Form eintragen. Steht ein echter Schlüssel im Commit: den Commit selbst ersetzen, "
              "solange er nicht gepusht ist, und Simon sagen, dass der Schlüssel gesperrt werden muss."
              % (len(rot), "\n- ".join(rot[:HOECHSTENS]),
                 "Dazu Warnungen:\n- %s\n" % "\n- ".join(gelb[:HOECHSTENS]) if gelb else ""), file=sys.stderr)
        return 2
    if gelb:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
              "Sicherheits-Schranke nach dem Commit, Warnungen zum Bewerten:\n- " + "\n- ".join(gelb[:HOECHSTENS])}},
              ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
