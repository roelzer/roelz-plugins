#!/usr/bin/env python3
"""Schwerere Prüfaufgaben für Dev-Team 4.0 (s1–s4): Mechanik von `pruefstein.py`, eigener Ordner `schwer/`.

p1–p3 und a6 bestand jeder Weg; damit ließen sich Wege nicht trennen. Hier gibt Claude nur Thema und Schwierigkeit vor
(`schwer/themen/`), Gemini wählt die Fallen und schreibt Auftrag und verdeckte Abnahme. Eingefroren vor jedem Umbau.
Gemessen wird mit `wege.py`.

  python3 pilot-auswertung/schwer.py erzeugen s1 [--rueckmeldung schwer/rueckmeldung/s1-runde2.md]
  python3 pilot-auswertung/schwer.py referenz
  python3 pilot-auswertung/schwer.py einfrieren --stand <commit>
  python3 pilot-auswertung/schwer.py pruefsummen
"""
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("pruefstein_schwer", os.path.join(HIER, "pruefstein.py"))
ps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ps)

ps.PS = os.path.join(HIER, "schwer")
ps.AUFGABEN_JSON = os.path.join(ps.PS, "aufgaben.json")
ps.GEMINI_ROH = os.path.join(ps.PS, "gemini")
ps.LIMIT_DIR = os.path.join(ps.PS, "limit-gestoert")
# Nur die starken Modelle: Die Entwürfe der Flash-Stufe (s1, s4 vom 24.12.2026, `schwer/gemini/*-verworfen.json`) waren
# wieder so leicht wie p1–p3. Bei 503 (Andrang) wird länger gewartet statt ausgewichen.
ps.GEMINI_MODELLE = ["gemini-4-helium", "gemini-4-hydrogen"]
URL = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
WEITER = (404, 429, 500, 503)


def gemini(nachrichten, modelle):
    """Gemini über die eigene Schnittstelle (der Proxy setzt den Schlüssel nur im Kopf x-goog-api-key ein)."""
    versuche = []
    inhalt = [{"role": "model" if n["role"] == "assistant" else "user", "parts": [{"text": n["content"]}]}
              for n in nachrichten if n["role"] != "system"]
    system = "\n".join(n["content"] for n in nachrichten if n["role"] == "system")
    koerper = {"systemInstruction": {"parts": [{"text": system}]}, "contents": inhalt,
               "generationConfig": {"temperature": 1.0, "responseMimeType": "application/json", "maxOutputTokens": 60000}}
    for modell in modelle:
        for warten in (0, 10, 20, 30, 45, 60):
            time.sleep(warten)
            req = urllib.request.Request(URL % modell, data=json.dumps(koerper).encode(),
                                         headers={"Content-Type": "application/json", "x-goog-api-key": "platzhalter"})
            try:
                with urllib.request.urlopen(req, timeout=500) as r:
                    a = json.loads(r.read().decode())
            except urllib.error.HTTPError as e:
                if e.code not in WEITER:
                    raise ps.vg.Fehler("Gemini HTTP %s: %r" % (e.code, e.read()[:300]))
                versuche.append("%s: %s" % (modell, e.code))
                if e.code in (404, 429):
                    break
                continue
            except (TimeoutError, urllib.error.URLError) as e:
                versuche.append("%s: %s" % (modell, type(e).__name__))
                break
            text = "".join(t.get("text", "") for t in a["candidates"][0].get("content", {}).get("parts", []))
            try:
                json.loads(text)
            except ValueError:
                versuche.append("%s: kein vollständiges JSON (%s)" % (modell, a["candidates"][0].get("finishReason")))
                break
            return modell, text, versuche
    raise ps.vg.Fehler("Alle Gemini-Modelle erschöpft: " + ", ".join(versuche))


ps.gemini = gemini

if __name__ == "__main__":
    sys.exit(ps.main())
