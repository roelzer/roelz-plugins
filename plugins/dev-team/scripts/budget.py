#!/usr/bin/env python3
"""Kostenwächter: zählt die Agentenläufe eines Auftrags gegen ein Budget (Mechanik statt Text).

Anlass: Pilot mit vollem Team 30 $ gegen 3 $ ohne Plugin, ein Arm lief ins 5-Stunden-Limit; Pilot M7: 87 Agentenläufe
in 11,5 Stunden. Es gab keine Obergrenze.

Wie gezählt wird: Starts in .dev-team/kennzahlen.jsonl (schreibt agenten-log.sh) seit Auftragsbeginn – das ist der
Zeitpunkt, zu dem .dev-team/budget zuletzt geschrieben wurde; ohne diese Datei die letzten 12 Stunden.
Budget (erstes Vorhandene gilt):
  1. .dev-team/budget: Zahl (Simons Budget für diesen Auftrag oder seine Erhöhung „noch 10 Läufe“) oder Größe
     (werkzeug, app, gross, lang). Wird bei „Budget: höchstens N Agentenläufe“ im Auftrag automatisch geschrieben,
     „lang“ bei einem ausdrücklich mehrtägigen Auftrag („drei Tage durch“, „mehrtägig“, „Budget: lang“).
  2. "agentenlaeufe_max" in .claude/dev-team.json (Zahl oder Größe; „lang“ gilt dort nicht – sonst wäre jeder
     Auftrag ein langer).
  3. Standard: besetzung kunde/voll → gross, sonst app.
Standards je Größe (Begründung in STANDARD_GRUND):
  werkzeug 4, app 25, gross 60, lang 200 (nur je Auftrag). Harte Obergrenze für jede Zahl: 300.
Ab 80 % ein Hinweis an den Projektleiter, ab 100 % „herunterstufen oder Simon fragen“. Über dem Budget wird nur
gesperrt, wer kein Pflichtprüfer ist (reviewer, sicherheitspruefer laufen immer – mit Hinweis). Bei „lang“ zusätzlich
bei 25, 50 und 75 % eine Fortschrittsmeldung (Stand sichern: STATUS, Übergabe, ZIEL committen und pushen).

Aufrufe:
  budget.py hook <projekt> <rolle>   (aus agenten-log.sh vor einem Agentenstart; Exit 3 = gesperrt, nichts loggen)
  budget.py bericht [<projekt>]      Verbrauch für den Abschlussbericht
  budget.py merken <projekt> <text>  Budget aus dem Auftragstext übernehmen (UserPromptSubmit)
Nie ein Absturz: kaputte oder fehlende Dateien gelten als leer.
"""
import json
import os
import re
import sys
import time

STANDARD = {"werkzeug": 4, "app": 25, "gross": 60, "lang": 200}
HARTE_GRENZE = 300
STANDARD_GRUND = {
    "werkzeug": "Werkzeug braucht laut Grundgesetz keinen Agenten; 4 reichen für Reviewer, eine Nachprüfung und Puffer.",
    "app": "App nach Bedarf: Planung 2, Designer 1–2, Tester 2, Prüfwelle 4–6, Fix-Runde mit Nachprüfung 2–4, Puffer.",
    "gross": "Meilensteine (je Prüfwelle ~6, je Paket 2–3 Läufe); Pilot M7 lief mit 87 Läufen ohne Halt durch.",
    "lang": "Mehrtägiger Auftrag (Simon: „drei Tage durch“): etwa 2–3 Pilot-M7-Tage zu je ~87 Läufen, abzüglich der "
            "Pausen im Nutzungslimit; nur wenn der Auftrag es sagt, nie als Projekt-Standard.",
}
PFLICHT = ("reviewer", "sicherheitspruefer")
FENSTER_OHNE_BUDGET = 12 * 3600
GROESSEN = {"werkzeug": "werkzeug", "tool": "werkzeug", "klein": "werkzeug", "app": "app", "normal": "app",
            "gross": "gross", "groß": "gross", "voll": "gross", "kunde": "gross",
            "lang": "lang", "langlauf": "lang", "mehrtägig": "lang", "mehrtaegig": "lang"}
AUFTRAG_BUDGET = re.compile(r"(?:budget|höchstens|hoechstens|maximal|max\.?)\D{0,25}?(\d{1,4})\s*agentenl(?:ä|ae)uf",
                            re.I)
# Ausdrücklich mehrtägig – nur klare Worte („drei Tage durch“, „mehrtägig“, „Budget: lang“), nicht „in drei Tagen fertig“.
AUFTRAG_LANG = re.compile(r"budget\s*:?\s*lang\b|\bmehrt(?:ä|ae)gig|\blanglauf\b|\blanger\s+auftrag\b"
                          r"|(?:ü|ue)ber\s+mehrere\s+tage|\b(?:\d|zwei|drei|vier|f(?:ü|ue)nf|sechs|sieben)\s+tage?\s+"
                          r"(?:durch|am\s+st(?:ü|ue)ck|durchgehend|ohne\s+pause)", re.I)


def _lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def _wert(roh, lang_erlaubt=True):
    """Zahl oder Größenwort -> (zahl, quelle) oder (None, None). Jede Zahl höchstens HARTE_GRENZE."""
    if isinstance(roh, bool):
        return None, None
    if isinstance(roh, (int, float)) and roh > 0:
        return min(int(roh), HARTE_GRENZE), None
    text = str(roh or "").strip().lower()
    if re.fullmatch(r"\d{1,5}", text) and int(text) > 0:
        return min(int(text), HARTE_GRENZE), None
    if text in GROESSEN and (lang_erlaubt or GROESSEN[text] != "lang"):
        return STANDARD[GROESSEN[text]], GROESSEN[text]
    return None, None


def einstellungen(projekt):
    try:
        d = json.loads(_lies(os.path.join(projekt, ".claude", "dev-team.json")) or "{}")
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def budget(projekt):
    """-> (max, quelle, fenster_ab_ts oder None)"""
    datei = os.path.join(projekt, ".dev-team", "budget")
    if os.path.isfile(datei):
        n, groesse = _wert(_lies(datei).split("\n", 1)[0])
        try:
            ab = int(os.path.getmtime(datei))
        except OSError:
            ab = None
        if n:
            return n, ("Größe " + groesse if groesse else "Auftrag") + " (.dev-team/budget)", ab
    else:
        ab = None
    e = einstellungen(projekt)
    n, groesse = _wert(e.get("agentenlaeufe_max"), lang_erlaubt=False)
    if n:
        return n, "agentenlaeufe_max" + (" = " + groesse if groesse else "") + " in .claude/dev-team.json", ab
    groesse = "gross" if str(e.get("besetzung", "")).lower() in ("kunde", "voll") else "app"
    return STANDARD[groesse], "Standard " + groesse, ab


def laeufe(projekt, ab):
    """Starts (und Rollen) in .dev-team/kennzahlen.jsonl ab Zeitstempel ab."""
    starts, rollen, dauer, offen = 0, {}, 0, {}
    for zeile in _lies(os.path.join(projekt, ".dev-team", "kennzahlen.jsonl")).splitlines():
        try:
            d = json.loads(zeile)
            ts = int(d.get("ts", 0))
        except (ValueError, TypeError, AttributeError):
            continue
        if ts < ab:
            continue
        agent = str(d.get("agent", "") or "?")
        if d.get("ereignis") == "start":
            starts += 1
            rollen[agent] = rollen.get(agent, 0) + 1
            offen.setdefault(agent, []).append(ts)
        elif d.get("ereignis") == "ende" and offen.get(agent):
            dauer += max(0, ts - offen[agent].pop(0))
    return starts, rollen, dauer


def gilt(projekt):
    """Nur in Dev-Team-Projekten zählen."""
    return any(os.path.exists(os.path.join(projekt, p)) for p in
               (os.path.join(".dev-team", "budget"), os.path.join(".claude", "dev-team.json")))


def rolle_kurz(rolle):
    r = (rolle or "").lower().rsplit(":", 1)[-1]
    return r[len("dev-team-"):] if r.startswith("dev-team-") else r


def meldung(n, maximum, rolle, lang=False):
    """n = Nummer dieses Laufs. -> (stufe, text, sperren). lang: Fortschrittsmeldung bei 25/50/75 %."""
    pflicht = rolle_kurz(rolle) in PFLICHT
    erhoehen = ("Erlaubt Simon mehr, schreib die Zahl zusätzlicher Läufe nach .dev-team/budget "
                "(z. B. `echo 10 > .dev-team/budget`, zählt ab dann neu).")
    if n > maximum and not pflicht:
        return 100, ("⛔ Dev-Team-Kostenwächter: Budget von %d Agentenläufen ist verbraucht (das wäre Lauf %d). "
                     "Herunterstufen: nur noch Pflicht-Prüfer (reviewer, bei Risiko sicherheitspruefer), den Rest "
                     "selbst erledigen – oder Simon fragen. %s" % (maximum, n, erhoehen)), True
    if n > maximum:
        return 100, ("Dev-Team-Kostenwächter: Agentenlauf %d von %d – über dem Budget, läuft nur als Pflicht-Prüfer. "
                     "Keine weiteren Rollen; Simon fragen, bevor mehr nötig ist. %s Im Abschlussbericht den Verbrauch "
                     "nennen." % (n, maximum, erhoehen)), False
    if n == maximum:
        return 100, ("Dev-Team-Kostenwächter: Agentenlauf %d von %d – Budget erreicht. Ab jetzt herunterstufen (nur noch "
                     "Pflicht-Prüfer: reviewer, bei Risiko sicherheitspruefer; andere Rollen werden gesperrt) oder "
                     "Simon fragen. %s Im Abschlussbericht den Verbrauch nennen." % (n, maximum, erhoehen)), False
    if lang and n * 5 < maximum * 4 and n in (maximum // 4, maximum // 2, maximum * 3 // 4) and n > 0:
        return n * 100 // maximum, ("Dev-Team-Kostenwächter (langer Auftrag): Agentenlauf %d von %d (%d %%). "
                                    "Abschnitt sichern, bevor das Nutzungslimit kommt: Kasten in docs/STATUS.md, "
                                    "docs/SITZUNGSUEBERGABE.md (nächster Schritt, offene Pakete) und Haken in "
                                    "docs/ZIEL.md aktuell, committen, Arbeitszweig pushen." % (n, maximum, n * 100 // maximum)), False
    if n * 5 >= maximum * 4:
        return 80, ("Dev-Team-Kostenwächter: Agentenlauf %d von %d (80 %% des Budgets). Plane den Rest so, dass die "
                    "Pflicht-Prüfer (reviewer, bei Risiko sicherheitspruefer) noch Platz haben; Unnötiges selbst "
                    "erledigen." % (n, maximum)), False
    return 0, "", False


def hook(projekt, rolle, jetzt=None):
    """-> (exit_code, ausgabe). Exit 3 = sperren (Start nicht loggen)."""
    if not gilt(projekt):
        return 0, ""
    jetzt = int(jetzt or time.time())
    maximum, quelle, ab = budget(projekt)
    starts, _, _ = laeufe(projekt, ab if ab is not None else jetzt - FENSTER_OHNE_BUDGET)
    stufe, text, sperren = meldung(starts + 1, maximum, rolle, lang="Größe lang" in quelle)
    if not stufe:
        return 0, ""
    if sperren:
        aus = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                      "permissionDecisionReason": text}}
        return 3, json.dumps(aus, ensure_ascii=False)
    return 0, json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}},
                         ensure_ascii=False)


def bericht(projekt, jetzt=None):
    jetzt = int(jetzt or time.time())
    maximum, quelle, ab = budget(projekt)
    starts, rollen, dauer = laeufe(projekt, ab if ab is not None else jetzt - FENSTER_OHNE_BUDGET)
    teile = ", ".join("%s %d" % (r, n) for r, n in sorted(rollen.items(), key=lambda x: (-x[1], x[0])))
    return ("Verbrauch: %d von %d Agentenläufen (%s)%s; Agentenzeit %d min; Kosten: nicht erfasst (Abo-Anzeige /cost)."
            % (starts, maximum, quelle, ": " + teile if teile else "", round(dauer / 60)))


def merken(projekt, text):
    """Budget aus dem Auftragstext nach .dev-team/budget. -> Hinweistext oder None.
    Eine Zahl geht vor „lang“. Steht derselbe Wert schon dort, bleibt die Datei unberührt (sonst setzte jede
    Nachricht mit „mehrtägig“ die Zählung zurück)."""
    m = AUFTRAG_BUDGET.search(text or "")
    if m and int(m.group(1)) >= 1:
        wert = str(min(int(m.group(1)), HARTE_GRENZE))
    elif AUFTRAG_LANG.search(text or ""):
        wert = "lang"
    else:
        return None
    datei = os.path.join(projekt, ".dev-team", "budget")
    if _lies(datei).split("\n", 1)[0].strip().lower() == wert:
        return None
    try:
        os.makedirs(os.path.join(projekt, ".dev-team"), exist_ok=True)
        with open(datei, "w", encoding="utf-8") as f:
            f.write(wert + "\n")
    except OSError:
        return None
    if wert == "lang":
        return ("Dev-Team-Kostenwächter: langer, mehrtägiger Auftrag notiert – Stufe „lang“, höchstens %d Agentenläufe "
                "(.dev-team/budget, harte Obergrenze %d). Trage `Budget: lang` in docs/ZIEL.md ein (übersteht "
                "Sitzungswechsel). Nach jedem Abschnitt Stand sichern (STATUS, docs/SITZUNGSUEBERGABE.md, ZIEL; "
                "committen, pushen) – das Nutzungslimit kommt ohne Vorwarnung. Verbrauch im Abschlussbericht "
                "(`python3 \"%s\" bericht`)." % (STANDARD["lang"], HARTE_GRENZE, os.path.abspath(__file__)))
    n = int(wert)
    return ("Dev-Team-Kostenwächter: Budget für diesen Auftrag notiert – höchstens %d Agentenläufe (.dev-team/budget). "
            "Ein Hook zählt jeden Agentenstart mit; über dem Budget laufen nur noch Pflicht-Prüfer (reviewer). "
            "Plane die Läufe vorher und nenne im Abschlussbericht den Verbrauch (`python3 \"%s\" bericht`)."
            % (n, os.path.abspath(__file__)))


def main(argv):
    try:
        if len(argv) >= 3 and argv[0] == "hook":
            code, aus = hook(argv[1], argv[2])
            if aus:
                print(aus)
            return code
        if argv and argv[0] == "bericht":
            projekt = argv[1] if len(argv) > 1 else os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
            print(bericht(projekt))
            return 0
        if len(argv) >= 3 and argv[0] == "merken":
            text = merken(argv[1], argv[2])
            if text:
                print(text)
            return 0
    except Exception:  # Hook darf nie die Arbeit blockieren
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
