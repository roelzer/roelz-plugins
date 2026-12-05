#!/usr/bin/env python3
"""Stop-Hook-Teil: Eine Fertigmeldung endet mit Vorschlägen für die nächsten Schritte.

Simon, 03.12.2026: „Leute prompten nicht mehr, sondern die KI fragt, ob sie was machen soll.“ Als Regel im
Grundgesetz wirkte das nicht (Messfall naechste-schritte: 0/2 mit und ohne Regel). Darum mechanisch: Meldet die
letzte Antwort eine fertige Aufgabe und schlägt keine nächsten Schritte vor, wird das Anhalten einmal blockiert.

Eingabe: Stop-Hook-JSON auf stdin. Ausgabe: JSON {"decision":"block",...} oder nichts. Nie blockierend bei Fehlern.
"""
import io
import json
import re
import sys

FERTIG = re.compile(
    r"\b(fertig|erledigt|umgesetzt|gebaut|läuft grün|laeuft gruen|ist auf `?main`?|zusammengeführt|bestanden|"
    r"liegt (im|unter|in)|gibt .{0,40} aus)\b", re.IGNORECASE)
VORSCHLAG = re.compile(
    r"(nächste[nr]? schritte?|naechste[nr]? schritte?|als nächstes|als naechstes|vorschl[äa]ge?|soll ich|"
    r"möchtest du|willst du|wenn du willst)", re.IGNORECASE)
# Die Ergänzung wird oft die letzte, eigene Nachricht. Steht darin nur die Schrittliste, sieht der Leser (und die
# Messung, die nur die letzte Nachricht bewertet) nicht mehr, was entstanden ist – darum zuerst ein Satz Ergebnis.
GRUND = ("Bevor du aufhörst: Schließ mit 1–3 konkreten nächsten Schritten zum Anklicken ab (je ein Satz was und "
         "warum, geschätzte Dauer, deine Empfehlung zuerst; Frage-Werkzeug mit Auswahl, wenn vorhanden). "
         "Diese Schlussnachricht muss für sich allein verständlich sein: beginne mit dem Ergebnis deiner letzten "
         "Antwort in Kurzform – was entstanden ist und wo (Datei, Adresse), bei Berichten und Beschlüssen jede "
         "Entscheidung mit Begründung und Sicherheit. Nur diese Ergänzung, keine neue Arbeit. "
         "Grundgesetz „Am Ende fragst du, was als Nächstes kommt“.")


def letzte_antwort(eingabe):
    text = eingabe.get("last_assistant_message") or ""
    if text:
        return text
    pfad = eingabe.get("transcript_path")
    if not pfad:
        return ""
    try:
        for zeile in open(pfad, encoding="utf-8"):
            try:
                e = json.loads(zeile)
            except ValueError:
                continue
            m = e.get("message") if isinstance(e, dict) else None
            if isinstance(m, dict) and m.get("role") == "assistant":
                teile = [c.get("text", "") for c in m.get("content", []) if isinstance(c, dict) and c.get("type") == "text"]
                if any(teile):
                    text = "\n".join(teile)
    except OSError:
        return ""
    return text


def braucht_vorschlaege(text):
    text = (text or "").strip()
    if len(text) < 200:          # kurze Antworten, Rückfragen, Zwischenstände
        return False
    if text.rstrip("` \n").endswith("?"):
        return False
    if VORSCHLAG.search(text[-1200:]):
        return False
    return bool(FERTIG.search(text))


def main():
    try:
        eingabe = json.load(io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8"))
    except (ValueError, OSError):
        return 0
    if eingabe.get("stop_hook_active"):
        return 0
    if braucht_vorschlaege(letzte_antwort(eingabe)):
        print(json.dumps({"decision": "block", "reason": GRUND}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
