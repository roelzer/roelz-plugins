#!/usr/bin/env python3
"""Name des Auftraggebers für die Recherche-Skills (Einstellung DEV_TEAM_AUFTRAGGEBER, wie im Dev-Team).

Die Skills nennen den Auftraggeber „Simon“. Ist ein anderer Name eingestellt, gibt der Sitzungsstart einen Satz aus,
dass „Simon“ diesen Namen meint. Ohne Einstellung (oder bei „Simon“) keine Ausgabe – alles wie bisher.
"""
import os
import re


def name(umgebung=None):
    roh = (umgebung if umgebung is not None else os.environ).get("DEV_TEAM_AUFTRAGGEBER", "")
    sauber = re.sub(r"[^\w .\-]", "", roh).replace("_", " ")
    sauber = re.sub(r"\s+", " ", sauber).strip(" .-")[:40].strip()
    return sauber if sauber and sauber.lower() != "simon" else None


def kontext_satz(umgebung=None):
    n = name(umgebung)
    if not n:
        return ""
    return "Auftraggeber: %s. Wo die Recherche-Skills „Simon“ sagen, ist %s gemeint: sprich %s mit Namen an." % (n, n, n)


if __name__ == "__main__":
    satz = kontext_satz()
    if satz:
        print(satz)
