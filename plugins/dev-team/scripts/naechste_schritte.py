#!/usr/bin/env python3
"""Stop-Hook-Teil: Eine Fertigmeldung endet mit Vorschlägen für die nächsten Schritte.

Simon, 03.12.2026: „Leute prompten nicht mehr, sondern die KI fragt, ob sie was machen soll.“ Als Regel im
Grundgesetz wirkte das nicht (Messfall naechste-schritte: 0/2 mit und ohne Regel). Darum mechanisch: Meldet die
letzte Antwort eine fertige Aufgabe und schlägt keine nächsten Schritte vor, wird das Anhalten einmal blockiert.

Seit 3.74 auch der Fragereflex (Einsatz vom 10.12.2026: „Soll ich es auf das Dokument ansetzen, zum Beispiel den
Kritiker …?“ trotz „Entscheiden statt fragen“; Messfall team-einsetzen-statt-fragen 0/2, mit Textregel weiter 0/2):
Endet die Antwort mit der Frage, ob Team, Agent, Rat oder eine Prüfung eingesetzt werden soll, wird das Anhalten
einmal blockiert – entscheiden und einsetzen. Freigaben (Löschen, Veröffentlichen, Kosten …) bleiben Fragen.

Eingabe: Stop-Hook-JSON auf stdin. Ausgabe: JSON {"decision":"block",...} oder nichts. Nie blockierend bei Fehlern.
"""
import io
import json
import re
import sys

FERTIG = re.compile(
    r"\b(fertig|erledigt|umgesetzt|gebaut|läuft grün|laeuft gruen|ist auf `?main`?|zusammengeführt|bestanden|"
    r"liegt (im|unter|in)|gibt .{0,40} aus)\b", re.IGNORECASE)
# Seit 3.77: Ein Vorschlag ist eine Auswahl (Liste nach „Nächste Schritte“ o. ä.) oder ein Angebot mit Frage.
# „Als Nächstes würde ich …“ als einzelner Satz zählt nicht mehr (Messfall naechste-schritte, 10.12.2026: 2/3,
# der gescheiterte Lauf endete genau so und kam am Hook vorbei).
VORSCHLAG = re.compile(
    r"(nächste[nr]? schritte?|naechste[nr]? schritte?|als nächstes|als naechstes|vorschl[äa]ge?)[^\n]{0,60}?"
    r"(\s\(?\d+[.)]\s|(\n\s*)+(\*\*)?(\(?\d+[.)]|[-*•–→])\s?)"
    r"|soll ich|möchtest du|willst du|wenn du willst", re.IGNORECASE)
# Die Ergänzung wird oft die letzte, eigene Nachricht. Steht darin nur die Schrittliste, sieht der Leser (und die
# Messung, die nur die letzte Nachricht bewertet) nicht mehr, was entstanden ist – darum zuerst ein Satz Ergebnis.
GRUND = ("Bevor du aufhörst: Schließ mit 1–3 konkreten nächsten Schritten zum Anklicken ab (je ein Satz was und "
         "warum, geschätzte Dauer, deine Empfehlung zuerst; Frage-Werkzeug mit Auswahl, wenn vorhanden). "
         "Diese Schlussnachricht muss für sich allein verständlich sein: beginne mit dem Ergebnis deiner letzten "
         "Antwort in Kurzform – was entstanden ist und wo (Datei, Adresse), bei Berichten und Beschlüssen jede "
         "Entscheidung mit Begründung und Sicherheit. Nur diese Ergänzung, keine neue Arbeit. "
         "Grundgesetz „Am Ende fragst du, was als Nächstes kommt“.")


ERLAUBNIS = re.compile(
    r"(soll ich|sollen wir|möchtest du,? dass|willst du,? dass|sag (mir )?(kurz )?bescheid,? ob|sag mir,? ob|"
    r"gib (mir )?bescheid,? ob|darf ich|einverstanden\?|passt (dir )?das so\?|so starten\?|"
    r"(sag|sagen sie|antworte|antworten sie|schreib|schreiben sie)\b.{0,25}\bja\b.{0,15}\bdann\b)", re.IGNORECASE)
EINSATZ = re.compile(
    r"(kritiker|rechercheur|\brat\b|\bteam\b|dev-team|\bagent|prüfer|pruefer|reviewer|prüfung|pruefung|durchlauf|"
    r"gegenprüf|ansetze|einsetze|loslege|prüfen lasse)", re.IGNORECASE)
FREIGABE = re.compile(
    r"(lösch|loesch|veröffentlich|deploy|ausliefer|kosten|bezahl|\bkauf|merge|push|hochlad|überschreib|schlüssel|"
    r"passwort|zugangsdaten|konto|produktiv)", re.IGNORECASE)
ENTSCHEIDEN = ("Nicht fragen, ob du Team, Agent, Rat oder eine Prüfung einsetzen sollst – das entscheidest du "
               "(Grundgesetz „Entscheiden statt fragen“, Simon: „immer die Empfehlung nehmen“). Nimm deine Empfehlung: "
               "Setz die passende Prüfung jetzt ein und sag in einem Satz, was läuft und wann das Ergebnis kommt – oder "
               "sag, warum keine nötig ist. Fragen darfst du nur, was nur Simon kann (Löschen, Veröffentlichen, Kosten, "
               "Schlüssel).")


def fragt_ob_einsetzen(text):
    """True, wenn die Antwort mit einer Erlaubnisfrage zum Einsatz von Team, Agent oder Prüfung endet."""
    schluss = (text or "").strip()[-500:]
    treffer = list(ERLAUBNIS.finditer(schluss))
    if not treffer:
        return False
    umfeld = schluss[max(0, treffer[-1].start() - 300):]       # Einsatz darf im Absatz davor stehen
    anfang = max(schluss.rfind(z, 0, treffer[-1].start()) for z in ".!?\n")
    frage = schluss[anfang + 1:]                                # Freigabe zählt nur im Fragesatz selbst
    return bool(EINSATZ.search(umfeld)) and not FREIGABE.search(frage)


def agent_in_diesem_zug(eingabe):
    """True, wenn seit der letzten Nachricht des Nutzers ein Agent lief – dann sind Vorschläge echte Folgearbeit."""
    pfad = eingabe.get("transcript_path")
    if not pfad:
        return False
    lief = False
    try:
        with open(pfad, encoding="utf-8") as f:
            zeilen = f.readlines()
    except OSError:
        return False
    try:
        for zeile in zeilen:
            try:
                e = json.loads(zeile)
            except ValueError:
                continue
            m = e.get("message") if isinstance(e, dict) else None
            if not isinstance(m, dict):
                continue
            inhalt = m.get("content")
            if m.get("role") == "user" and (isinstance(inhalt, str) or any(
                    isinstance(c, dict) and c.get("type") == "text" for c in (inhalt or []))):
                lief = False
            elif m.get("role") == "assistant" and isinstance(inhalt, list):
                lief = lief or any(isinstance(c, dict) and c.get("type") == "tool_use"
                                   and c.get("name") in ("Agent", "Task") for c in inhalt)
    except OSError:
        return False
    return lief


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
    text = letzte_antwort(eingabe)
    if fragt_ob_einsetzen(text) and not agent_in_diesem_zug(eingabe):
        print(json.dumps({"decision": "block", "reason": ENTSCHEIDEN}, ensure_ascii=False))
    elif braucht_vorschlaege(text):
        print(json.dumps({"decision": "block", "reason": GRUND}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
