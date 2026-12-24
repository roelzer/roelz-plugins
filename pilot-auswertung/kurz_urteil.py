#!/usr/bin/env python3
"""Hauptzahl zu k1–k4: Läufe mit mindestens einem echten Fehler. Die Liste „Ansichtssache“ wurde vor dem zweiten
Messblock festgelegt (Begründung je Fall in kurz/README.md). Danach einmal berichtigt: k2 p3 und r4 (siehe README).

  python3 pilot-auswertung/wege.py abnahme && python3 pilot-auswertung/kurz_urteil.py
"""
import collections
import glob
import json
import os

LAEUFE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wege", "laeufe")
ANSICHTSSACHE = {"k1": ("r4",), "k2": ("p3", "r3", "r4", "r6", "r8"), "k3": ("r9", "r10"), "k4": ("p1", "p4", "r7")}


def urteil(kennung, faelle):
    """(echte Fehler, Ansichtssache) als Kürzel wie r4."""
    falsch = [f["id"].split("_")[0].lower() for f in faelle if not f["ok"]]
    return ([f for f in falsch if f not in ANSICHTSSACHE[kennung]], [f for f in falsch if f in ANSICHTSSACHE[kennung]])


def main():
    zeilen, je_weg = [], collections.defaultdict(list)
    for pfad in sorted(glob.glob(os.path.join(LAEUFE, "k[1-4]", "*", "*", "abnahme.json"))):
        kennung, weg, lauf = pfad.split(os.sep)[-4:-1]
        echt, ansicht = urteil(kennung, json.load(open(pfad, encoding="utf-8"))["faelle"])
        je_weg[weg].append(bool(echt))
        zeilen.append("| %s | %s | %s | %s | %s |" % (weg, kennung, lauf, ", ".join(echt) or "–", ", ".join(ansicht) or "–"))
    print("| Weg | Aufgabe | Lauf | echte Fehler | Ansichtssache |\n|---|---|---|---|---|\n" + "\n".join(sorted(zeilen)))
    for weg, werte in sorted(je_weg.items()):
        print("%s: %d von %d Läufen mit echtem Fehler" % (weg, sum(werte), len(werte)))


if __name__ == "__main__":
    main()
