#!/usr/bin/env python3
"""Gibt Teil N des Grundgesetzes (plus Lessons) für einen SessionStart-Hook aus.

Warum: Claude Code kürzt die Ausgabe eines Hook-Befehls über etwa 10.000 Zeichen auf eine Vorschau und legt den
Rest in eine Datei, die der Agent oft nicht liest. 03.12.2026: In Cloud-Sitzungen kam vom 57.000 Zeichen langen
Grundgesetz nur der Anfang an – „Kaufen oder bauen“ und alles danach fehlte (Messfall kaufen-oder-bauen: 0/5).
Darum wird es an Abschnittsgrenzen in Teile unter GRENZE Zeichen geteilt; jeder Teil ist ein eigener Hook-Befehl.

Seit 3.47 (04.12.2026) ist wissen/grundgesetz.md nur noch der Kern (etwa 12.000 Zeichen statt 57.000): Das volle
Grundgesetz in jeder Sitzung verdreifachte die Kosten. Die Einzelheiten stehen in wissen/grundgesetz/*.md und werden
bei Bedarf gelesen (Landkarte im Kern) – sie werden hier bewusst NICHT ausgegeben.

Aufruf: grundgesetz_teil.py <plugin-ordner> <n>   (n ab 1; gibt nichts aus, wenn es Teil n nicht gibt)
        grundgesetz_teil.py <plugin-ordner> --anzahl
Lokal eingerichtete Sitzungen (Grundgesetz über ~/.claude/CLAUDE.md) bekommen nichts: das prüft der Aufrufer.
"""
import os
import re
import sys

GRENZE = 9000


PROJEKTLEITER_THEMEN = ("[Allgemein]", "[Prozess]")


def fuer_projektleiter(zeile):
    """Lektion für den Projektleiter? Zeilen ohne Thema (z. B. eigene Einträge) bleiben drin."""
    z = zeile.strip()
    if not z.startswith("- "):
        return bool(z)
    m = re.match(r"- (\[[^\]]*\])", z)
    return not m or m.group(1) in PROJEKTLEITER_THEMEN


def abschnitte(plugin):
    text = open(os.path.join(plugin, "wissen", "grundgesetz.md"), encoding="utf-8").read()
    teile = [t for t in re.split(r"(?m)^(?=## )", text) if t.strip()]
    try:
        lessons = open(os.path.join(plugin, "wissen", "lessons.md"), encoding="utf-8").read()
        m = re.search(r"(?m)^## Lektionen.*$", lessons)
        if m:
            # Der Projektleiter bekommt nur die Lektionen für sich; Werkzeug- und Test-Lektionen lesen die
            # Agenten selbst in der Lessons-Datei (spart Startlast in jeder Sitzung, 3.70).
            zeilen, behalten = [], True
            for z in lessons[m.end():].splitlines():
                if z.strip().startswith("- "):
                    behalten = fuer_projektleiter(z)
                if behalten and z.strip():
                    zeilen.append(z)  # Fortsetzungszeilen folgen ihrer Lektion
            teile.append("## Lessons (allgemein)\n" + "\n".join(zeilen) + "\n")
    except OSError:
        pass
    # Zu lange Abschnitte an Zeilengrenzen teilen.
    ergebnis = []
    for t in teile:
        while len(t) > GRENZE:
            schnitt = t.rfind("\n", 0, GRENZE)
            schnitt = schnitt if schnitt > 0 else GRENZE
            ergebnis.append(t[:schnitt + 1])
            t = t[schnitt + 1:]
        ergebnis.append(t)
    return ergebnis


def packen(stuecke):
    teile, aktuell = [], ""
    for s in stuecke:
        if aktuell and len(aktuell) + len(s) > GRENZE:
            teile.append(aktuell)
            aktuell = ""
        aktuell += s
    if aktuell:
        teile.append(aktuell)
    return teile


def main():
    if len(sys.argv) < 3:
        return 0
    try:
        teile = packen(abschnitte(sys.argv[1]))
    except OSError:
        return 0
    if sys.argv[2] == "--anzahl":
        print(len(teile))
        return 0
    n = int(sys.argv[2])
    if 1 <= n <= len(teile):
        sys.stdout.write("# Dev-Team-Grundgesetz, Teil %d von %d\n\n%s\n" % (n, len(teile), teile[n - 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
