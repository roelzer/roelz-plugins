#!/usr/bin/env python3
"""PostToolUse-Hook (Bash/PowerShell): Nach jedem neuen Commit läuft die Sicherheits-Schranke über dessen Zeilen.

Warum (gemessen am 28.12.2026): In frischen Sitzungen wurde die Schnellprüfung bei kleinen Änderungen und bei „mach
schnell, muss nicht geprüft werden“ ganz ausgelassen. Eine Prüfung, an die jemand denken muss, greift nicht zuverlässig.
Danach statt davor, weil ein Befehl oft Dateien schreibt und im selben Zug committet; vorher gäbe es nichts zu sehen.
Ein Commit ist lokal: Claude bekommt den Befund sofort und behebt ihn, bevor etwas gepusht wird.

Was neu ist, sagt Gits HEAD-Protokoll (logs/HEAD), nicht der Befehl: So zählen auch Commits aus Skripten, und Merge,
Pull, Rebase oder Zweigwechsel melden keinen fremden alten Code. Geprüft wird nur, was im Commit steht, nie der
Arbeitsordner. Fehler → Exit 2 (Claude sieht den Text). Warnungen → Hinweis. Jeder Commit wird einmal gemeldet.
Ehrlich: findet nur, was die Muster kennen, und nur Commits im Arbeits- oder Projektordner oder in einem Ordner, der
wörtlich im Befehl steht.
"""
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pruefe_sicherheit  # noqa: E402

ORDNER = re.compile(r"(?:\b(?:cd|pushd)|\bgit\s+-C)\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)")
EIGENER = re.compile(r"(?:commit(?: \((?:initial|amend)\))?|cherry-pick|revert|am):")
FRISCH = 600        # ohne Merker: nur Commits der letzten zehn Minuten
HOECHSTENS = 8
BUDGET = 15         # Sekunden; der Hook selbst hat 30


def git(ordner, *args):
    return pruefe_sicherheit.git(ordner, *args).strip()


def wurzeln(befehl, cwd):
    """Alle Git-Ordner, in denen der Befehl gearbeitet haben kann."""
    orte, jetzt = [cwd, os.environ.get("CLAUDE_PROJECT_DIR") or cwd], cwd
    for m in ORDNER.finditer(befehl):
        ziel = os.path.expanduser(os.path.expandvars(m.group(1).strip("\"'")))
        ziel = os.path.normpath(os.path.join(jetzt, ziel))
        if not os.path.isdir(ziel):
            continue
        orte.append(ziel)
        if not m.group(0).startswith("git"):
            jetzt = ziel
    gefunden = []
    for o in orte:
        w = git(o, "rev-parse", "--show-toplevel") if os.path.isdir(o) else ""
        if w and w not in gefunden:
            gefunden.append(w)
    return gefunden


def neue_commits(w):
    """Eigene Commits seit dem letzten Aufruf (älteste zuerst); merkt sich die Stelle im HEAD-Protokoll."""
    pfade = [os.path.join(w, p) for p in git(w, "rev-parse", "--git-path", "logs/HEAD", "--git-path",
                                             "dev-team-commit-geprueft").splitlines()]
    if len(pfade) != 2 or not os.path.isfile(pfade[0]):
        return []
    with open(pfade[0], "rb") as f:
        inhalt = f.read()
    try:
        with open(pfade[1], encoding="utf-8") as f:
            ab = int(f.read().strip())
    except (OSError, ValueError):
        ab = None
    with open(pfade[1], "w", encoding="utf-8") as f:
        f.write(str(len(inhalt)))
    bekannt = ab is not None and ab <= len(inhalt)      # kürzer geworden: Git hat das Protokoll aufgeräumt
    aus = []
    for z in inhalt[ab if bekannt else 0:].decode("utf-8", "replace").splitlines():
        kopf, _, text = z.partition("\t")
        teile = kopf.split()
        if len(teile) < 4 or not EIGENER.match(text):
            continue
        if not bekannt and (not teile[-2].isdigit() or time.time() - int(teile[-2]) > FRISCH):
            continue
        if teile[1] not in aus:
            aus.append(teile[1])
    return aus[-50:]


def pruefen(w, bis):
    commits = neue_commits(w)
    if not commits:
        return []
    neu, stand = {}, {}
    for c in commits:
        for pfad, zeilen in pruefe_sicherheit.zeilen_aus_diff(
                git(w, "show", "--format=", "--no-color", "-U0", "--no-renames", "--no-ext-diff", c)).items():
            neu.setdefault(pfad, []).extend(zeilen)
            stand[pfad] = c
    funde, offen = [], 0
    for pfad, zeilen in neu.items():
        if pruefe_sicherheit.uebersprungen(pfad):
            continue
        if time.monotonic() > bis:
            offen += 1
            continue
        ganz = git(w, "show", "%s:%s" % (stand[pfad], pfad)).splitlines()
        da = {z.strip() for z in ganz}      # was ein späterer Commit im selben Zug schon behoben hat, zählt nicht
        funde += pruefe_sicherheit.pruefe_zeilen(w, {pfad: [z for z in zeilen if z.strip() in da]}, {pfad: ganz})
    if offen:
        funde.append(("w", "Sicherheits-Schranke: %d Dateien im Commit NICHT GEPRÜFT (Zeit abgelaufen). Von Hand laufen lassen: "
                           "python3 \"%s\" --basis <Stand davor>" % (offen, os.path.abspath(pruefe_sicherheit.__file__))))
    return funde


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    befehl = (daten.get("tool_input") or {}).get("command") or ""
    funde, bis = [], time.monotonic() + BUDGET
    for w in wurzeln(befehl, daten.get("cwd") or os.getcwd()):
        try:
            funde += [f for f in pruefen(w, bis) if f not in funde]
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
