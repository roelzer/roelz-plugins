#!/usr/bin/env python3
"""UserPromptSubmit: Bei einem neuen Auftrag zuerst der Entwurf (Simon, 03.12.2026: „es soll immer Entwürfe geben …
auch für so kleinere Sachen … diese Demo dann einfach kleiner“). Text-Regeln allein wirkten nicht zuverlässig
(Messfall entwurf-zuerst 0–2/3), darum ein Hinweis direkt am Auftrag. Gibt nur etwas aus, wenn
- der Auftrag mit /dev-team:auftrag beginnt,
- kein Auftrag läuft (keine docs/STATUS.md im Projekt) und
- es nicht ausdrücklich ohne Oberfläche ist (Skript, Rechenhilfe, Kommandozeile) oder „ohne Entwurf“ sagt.
Seit 3.48.5 auch Kostenwächter: Nennt der Auftrag „Budget: höchstens N Agentenläufe“, schreibt budget.py die Zahl
nach .dev-team/budget (ein Hook statt eines zweiten Programmstarts je Nachricht).
"""
import json
import os
import re
import sys

OHNE = re.compile(r"ohne entwurf|kein entwurf|nur (analysieren|ein skript)|kommandozeile|\bcli\b|cron|skript\b", re.I)
HINWEIS = ("ENTWURF ZUERST (Dev-Team, Mechanik zur Regel „Mini-Entwurf“): Deine erste Arbeit in diesem Auftrag ist "
           "eine einzige HTML-Datei `entwurf.html` mit Beispieldaten und 2 groben Richtungen (Farbe, Aufbau) zum "
           "Umschalten – nur Aussehen und wichtigster Ablauf, keine echte Logik, keine Tests, kein git, kein Agent. "
           "Danach im Chat: Dateiname, ein Satz, eine Frage „Welche Richtung?“ mit deiner Empfehlung zuerst. "
           "Erst nach der Antwort (oder nach 10 Minuten: der Rat entscheidet) Logik, Tests und der Rest des Ablaufs. "
           "Nur bei Werkzeugen ohne Oberfläche entfällt der Entwurf.")


def hinweis(prompt, projekt):
    if not re.match(r"\s*/dev-team:auftrag\b", prompt or ""):
        return None
    if OHNE.search(prompt) or os.path.exists(os.path.join(projekt, "docs", "STATUS.md")):
        return None
    return HINWEIS


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    projekt = os.environ.get("CLAUDE_PROJECT_DIR") or daten.get("cwd") or os.getcwd()
    text = hinweis(daten.get("prompt", ""), daten.get("cwd") or os.getcwd())
    if "agentenl" in (daten.get("prompt") or "").lower():
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import budget
            notiz = budget.merken(projekt, daten.get("prompt", ""))
            if notiz:
                text = notiz + ("\n\n" + text if text else "")
        except Exception:
            pass
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}},
                         ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
