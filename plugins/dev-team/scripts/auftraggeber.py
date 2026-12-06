#!/usr/bin/env python3
"""Name des Auftraggebers – damit auch andere als Simon das Dev-Team nutzen können.

Regeln, Skills und Hinweise nennen den Auftraggeber „Simon“ (über tausend Stellen). Statt sie alle umzuschreiben,
gibt es eine Einstellung: die Umgebungsvariable DEV_TEAM_AUFTRAGGEBER (z. B. in ~/.claude/settings.json unter "env",
in .claude/settings.json des Projekts oder in den Variablen einer Cloud-Umgebung). Ist sie gesetzt, sagt der
Sitzungsstart: „Simon“ in den Regeln meint diesen Namen. Ohne Einstellung bleibt alles wie bisher.

Die Freigabe-Mechanik wird dadurch nicht schwächer: Wo ein Skript eine Zeile „Simon: …“ verlangt, gilt zusätzlich
genau eine Zeile mit dem eingestellten Namen – sonst nichts.

  python3 auftraggeber.py            gibt den Kontext-Satz aus (oder nichts, wenn nichts eingestellt ist)
"""
import os
import re
import sys

VARIABLE = "DEV_TEAM_AUFTRAGGEBER"
STANDARD = "Simon"


def name(umgebung=None):
    """Eingestellter Name, bereinigt (nur Buchstaben, Leerzeichen, Bindestrich, Punkt; höchstens 40 Zeichen), sonst None."""
    roh = (umgebung if umgebung is not None else os.environ).get(VARIABLE, "")
    sauber = re.sub(r"[^\w .\-]", "", roh, flags=re.UNICODE).replace("_", " ")
    sauber = re.sub(r"\s+", " ", sauber).strip(" .-")[:40].strip()
    return sauber or None


def anderer(umgebung=None):
    """Eingestellter Name, wenn er nicht Simon ist – sonst None (dann gilt alles wie bisher)."""
    n = name(umgebung)
    return n if n and n.lower() != STANDARD.lower() else None


def namen_muster(umgebung=None):
    """Regex-Teil für den Auftraggeber: Simon oder der eingestellte Name (wörtlich)."""
    n = anderer(umgebung)
    return "(?:%s|%s)" % (STANDARD, re.escape(n)) if n else STANDARD


def kontext_satz(umgebung=None):
    n = anderer(umgebung)
    if not n:
        return ""
    return ("Auftraggeber: %s. Wo Regeln, Skills, Agenten und Hinweise des Dev-Teams „Simon“ sagen (auch „Simons "
            "Freigabe“, „Simons Satz“, „Nur Simon“), ist %s gemeint: sprich %s mit Namen an und berichte an %s. "
            "Die Zeile für den Satz zum Veröffentlichen darf „%s: „…““ oder „Simon: „…““ heißen." % (n, n, n, n, n))


if __name__ == "__main__":
    satz = kontext_satz()
    if satz:
        print(satz)
    sys.exit(0)
