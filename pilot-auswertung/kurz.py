#!/usr/bin/env python3
"""Kurze Laien-Aufträge für Dev-Team 4.0 (k1–k4): Themen wie s1–s4, aber ohne genannte Fallen.

Die Aufträge s1–s4 schreiben jede Falle hin, deshalb besteht dort jeder Weg. Hier kürzt Gemini Auftrag und Abnahme:
nur Aufruf und Form von Ein- und Ausgabe bleiben. Mechanik von `schwer.py`, eigener Ordner `kurz/`, s1–s4 bleiben unberührt.
Gemessen wird mit `wege.py`.

  python3 pilot-auswertung/kurz.py erzeugen k1      # nie parallel, alle schreiben in dieselbe aufgaben.json
  python3 pilot-auswertung/kurz.py referenz
  python3 pilot-auswertung/kurz.py einfrieren --stand <commit>
  python3 pilot-auswertung/kurz.py pruefsummen
"""
import importlib.util
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("schwer_kurz", os.path.join(HIER, "schwer.py"))
_schwer = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_schwer)
ps = _schwer.ps

SCHWER = os.path.join(HIER, "schwer")
ps.PS = os.path.join(HIER, "kurz")
ps.AUFGABEN_JSON = os.path.join(ps.PS, "aufgaben.json")
ps.GEMINI_ROH = os.path.join(ps.PS, "gemini")
ps.LIMIT_DIR = os.path.join(ps.PS, "limit-gestoert")


def vorlage(kennung):
    """Auftrag und Abnahme der langen Fassung (k1 -> s1) als Vorlage für Gemini."""
    a = json.load(open(os.path.join(SCHWER, "aufgaben.json"), encoding="utf-8"))["s" + kennung[1:]]
    return "\n".join(["## Lange Fassung: Auftrag", ps.vg.lies(os.path.join(SCHWER, "auftraege", a["ordner"], "auftrag.md")),
                      "## Lange Fassung: Abnahme", "```python",
                      ps.vg.lies(os.path.join(SCHWER, "abnahme", a["skript"])), "```"])


def gemini(nachrichten, modelle):
    k = re.search(r"Kennung dieser Aufgabe: (k\d)", nachrichten[1]["content"]).group(1)
    if "## Lange Fassung: Auftrag" not in nachrichten[1]["content"]:
        nachrichten[1]["content"] += "\n" + vorlage(k)  # so steht die Vorlage auch in der gespeicherten Rohantwort
    return _schwer.gemini(nachrichten, modelle)


ps.gemini = gemini

if __name__ == "__main__":
    sys.exit(ps.main())
