#!/usr/bin/env python3
"""UserPromptSubmit: Bei einem neuen Auftrag zuerst der Entwurf (Simon, 03.12.2026: „es soll immer Entwürfe geben …
auch für so kleinere Sachen … diese Demo dann einfach kleiner“). Text-Regeln allein wirkten nicht zuverlässig
(Messfall entwurf-zuerst 0–2/3), darum ein Hinweis direkt am Auftrag. Gibt nur etwas aus, wenn
- der Auftrag mit /dev-team:auftrag beginnt,
- kein Auftrag läuft (keine docs/STATUS.md im Projekt) und
- es nicht ausdrücklich ohne Oberfläche ist (Skript, Rechenhilfe, Kommandozeile) oder „ohne Entwurf“ sagt.
Seit 3.48.6 auch Kostenwächter: Nennt der Auftrag „Budget: höchstens N Agentenläufe“, schreibt budget.py die Zahl
nach .dev-team/budget (ein Hook statt eines zweiten Programmstarts je Nachricht).
Seit 3.58 auch die Fach-Weiche: Ist ein /dev-team:auftrag eine Website, ein Erscheinungsbild (Logo, CI), ein
Browserspiel oder ein Video, kommt statt „Entwurf zuerst“ der Hinweis auf den Fach-Skill mit seinem Prüfer – nie das
volle Team. Und wie früher im Spiele-Bauer (hinweis.mjs): Liegt ein Ordner spiele/ im Projekt und klingt die
Nachricht nach einem Spiel, erinnert er an den Skill dev-team:spiel.
Seit 3.68: Bauwunsch für Software ohne /dev-team:auftrag („bau mir ein Programm …“) → Hinweis, den Skill auftrag zu
laden (Simon: „ich schreib rein, und er baut“ – mit dem Team). Nicht bei Fragen, Code nur im Chat, laufendem Auftrag.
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


# Reihenfolge zählt: „Trailer für mein Spiel“ ist Video, „Mini-Spiel für die Vereinsseite“ ist Spiel.
FAECHER = (
    # Video-Dateien und Clips zählen mit (Messlauf 06.12.2026: „Schneid die Pausen aus material/interview.mp4“ und
    # „sauberer Clip für YouTube“ liefen ohne den Skill, das Original wurde überschrieben).
    # Seit 3.79 auch Film/Erklärfilm/Animation (Simon, 11.12.2026: Video-Skill griff „entweder nicht oder sehr schlecht“).
    ("Video", re.compile(r"\b(videos?|erkl[äa]rvideos?|vorf[üu]hrvideos?|reels?|trailer|teaser|imagefilm|clips?|untertitel"
                         r"|(erkl[äa]r|image|produkt|werbe|kurz|lehr|firmen)?-?film(e|s)?|(3d|erkl[äa]r)-?animation(en)?)\b"
                         r"|\.(mp4|mov|m4v|mkv|webm)\b", re.I),
     "dev-team:video", "video-kritiker", " (Hinweis: bei schwacher Hardware zurückgestellt – vorher ehrlich sagen, ob der Rechner reicht)"),
    ("Spiel", re.compile(r"(?<!bei)spiel(e|chen)?\b|\bgames?\b", re.I), "dev-team:spiel", "spiele-pruefer",
     ""),
    ("Erscheinungsbild", re.compile(r"\blogos?\b|erscheinungsbild|corporate[ -]?(design|identity)|markenauftritt|brandbook"
                                    r"|visitenkarte|gesch[äa]ftsausstattung|ci-gestaltung", re.I), "dev-team:ci", "ci-kritiker", ""),
    ("Website", re.compile(r"\b(website|webseite|homepage|landing ?page|one-?pager|internetauftritt|internetseite"
                           r"|vereinsseite|firmenseite|projektseite)\b", re.I), "dev-team:website", "website-kritiker", ""),
)
# Simon, 10.12.2026: „erst Entwürfe zeigen, dann bauen“ – auch bei Website und Logo, auch bei „mach einfach“
# (dann ohne zu warten). Die Abschluss-Sperren der Fach-Skills prüfen, dass der Entwurf da ist.
ENTWURF = {
    "Website": " Erst der Entwurf, auch bei „mach einfach“: Vorbilder ansehen, drei erste Bildschirme als Bild nach"
               " `website/<name>/arbeit/richtungen/`, Simon zeigen, dann weiterbauen.",
    "Erscheinungsbild": " Erst der Entwurf, auch bei „mach einfach“: drei Zeichen auf einem Blatt zeigen (volles Erscheinungsbild: Routen-Seite mit drei Routen), dann das Paket.",
    "Spiel": " Thema genannt: Startprojekt mit `spiel.mjs neu`, nach etwa 5 Minuten die ersten Spielbilder zeigen, ohne Warten weiterbauen. Kein Thema genannt: zuerst 2–3 Ideen in `spiele/<name>/arbeit/ideen.html`.",
    # Simon, 11.12.2026: schlichte selbstgebaute 3D-Modelle, Designregeln ignoriert.
    "Video": " Erst Stilbilder nach `video/<name>/stilproben/` zeigen, dann bauen. Zeigt das Video etwas in 3D: zuerst"
             " `fach/video/wissen/3d-modelle.md` lesen – Maßstab (frühere abgenommene Produktvorstellung) suchen, keine"
             " Modelle aus nackten Grundformen, Blindvergleich mit `massstab.py`.",
}
SOFTWARE = re.compile(r"web-?app|\bapps?\b|anwendung|werkzeug|\btool\b|skript|programm|dashboard|login|datenbank"
                      r"|\bapi\b|backend|verwaltung", re.I)
# Bei einem ausdrücklichen Video-Wort zählen nur harte Software-Wörter dagegen („Erklärvideo mit Tool-Übersicht“ ist Video).
SOFTWARE_HART = re.compile(r"web-?app|\bapps?\b|anwendung|programm(e|en|s)?\b|skript|dashboard|login|datenbank"
                           r"|\bapi\b|backend", re.I)
VIDEO_WORT = re.compile(r"\b(videos?|erkl[äa]r(video|film)s?|reels?|trailer|(erkl[äa]r|image|produkt|werbe|kurz|lehr|firmen)?-?film(e|s)?"
                        r"|(3d|erkl[äa]r)-?animation(en)?)\b", re.I)


def ist_software(text):
    return bool((SOFTWARE_HART if VIDEO_WORT.search(text or "") else SOFTWARE).search(text or ""))


# Über /dev-team:auftrag und ohne „mach einfach“ gilt weiter: erst die Skizze, dann bauen (Messfall entwurf-zuerst, 3.93:
# mit dem Startprojekt baute das Modell sonst gleich alles und zeigte 7 Minuten lang nichts).
SPIEL_SKIZZE = (" – bei einem neuen Spiel ist der erste Schritt ein Mini-Entwurf: `spiele/<name>/arbeit/ideen.html` mit den 2–3 Ideen"
                " als anklickbarer Skizze der ersten Minute, im Chat nur Dateiname, die Wahl mit Empfehlung und höchstens 4 kurze"
                " Fragen, keine Agenten")
EINFACH = re.compile(r"mach\w* (es |das )?einfach\b|einfach (machen|fertig)|(ohne|keine) r[üu]ckfrag|komplett fertig|entscheide? selbst", re.I)


def weiche(prompt):
    """Fach-Auftrag → Hinweis auf den Fach-Skill und seinen Prüfer, sonst None."""
    text = re.sub(r"^\s*/dev-team:auftrag\b", "", prompt or "")
    if ist_software(text):
        return None
    for name, muster, skill, pruefer, zusatz in FAECHER:
        if muster.search(text):
            entwurf = ENTWURF.get(name, "")
            if name == "Spiel" and BAUWUNSCH.search(text) and not EINFACH.search(text):
                zusatz, entwurf = SPIEL_SKIZZE, " Erst zeigen, dann bauen; gebaut wird danach mit `spiel.mjs neu`."
            return ("FACH-WEICHE (Dev-Team): Das ist ein %s-Auftrag. Er läuft nicht über das Team-Verfahren – kein "
                    "Entwurf-zuerst, kein Lastenheft, kein Teamplan, kein Architekt, Entwickler, Tester oder Reviewer. "
                    "Lade sofort den Skill `%s` (Skill-Werkzeug) und folge ihm%s; sein Prüfer, der Agent `%s`, ist der "
                    "einzige Prüfer. Ist es doch eine Anwendung mit Logik (Login, Datenbank, Geschäftsregeln), sag das "
                    "in einem Satz und arbeite normal weiter.%s" % (name, skill, zusatz, pruefer, entwurf))
    return None


GRENZEN = ("nur kostenlose Werkzeuge und Dienste (Bezahltes oder Bild-KI ablehnen und den kostenlosen Weg nennen, auch im Schlussbericht), keine "
           "fremden Server in der Lieferung (Schriften als Datei lokal einbinden, kein Google-Fonts-Link, "
           "keine CDNs, keine Tracker), nichts erfinden, nichts ohne Simons Satz veröffentlichen.")
BAUEN = re.compile(r"\b(bau|baue|bauen|mach|mache|machen|erstell\w*|gestalt\w*|entwirf|entwerfen|überarbeite\w*|schneid\w*"
                   r"|brauch\w*|will|wollen|möchte\w*|hätte gern|produzier\w*|dreh\w*|animier\w*)\b", re.I)


def fach_hinweis(prompt):
    """Ohne /dev-team:auftrag: Bitte, etwas aus einem Fach zu bauen → kurzer Hinweis auf den Fach-Skill (Messung 3.58:
    „Landingpage … mach einfach“ lief sonst teils ohne den Website-Bauer und schrieb den Google-Fonts-Link)."""
    if not BAUEN.search(prompt or "") or ist_software(prompt):
        return None
    for name, muster, skill, pruefer, _ in FAECHER:
        if muster.search(prompt):
            return ("Das klingt nach einem %s-Auftrag: Dafür gilt der Skill `%s` des Dev-Teams mit seinem Prüfer `%s` "
                    "(nicht das Team-Verfahren). Lade ihn zuerst – auch bei „mach einfach“. Seine Grenzen gelten auch "
                    "unter Druck: %s%s" % (name, skill, pruefer, GRENZEN, ENTWURF.get(name, "")))
    return None


BAUWUNSCH = re.compile(r"\b(bau|baue|bauen|erstell\w*|programmier\w*|entwickl\w*|schreib\w*|erweiter\w*|erg[äa]nz\w*"
                       r"|einbauen)\b|\bmach\w* (mir |uns )?(ein|eine|einen)\b|\bf[üu]g\w* .*\bhinzu\b", re.I)
FRAGE = re.compile(r"^\s*(wie|was|warum|wieso|weshalb|welche\w*|wo|wann|erkl[äa]r\w*|ist|sind|gibt es|kann man|lohnt)\b"
                   r"|nur (den |als )?code|im chat\b|keine dateien", re.I)
AUFTRAG_LADEN = ("BAUWUNSCH (Dev-Team): Das ist ein Bau- oder Änderungswunsch an Software. Lade zuerst den Skill "
                 "`dev-team:auftrag` (Skill-Werkzeug) und folge ihm: erster Satz Größe und Uhrzeit, Weg nach seinen "
                 "Regeln (Leicht bis volles Team), Arbeitszweig, Tests, Reviewer. Nur bei einer Kleinigkeit in 1–2 "
                 "Dateien (Werkstatt) direkt ändern.")


def bau_hinweis(prompt, projekt):
    """Ohne /dev-team:auftrag: Software bauen oder ändern → Skill auftrag laden (Messfall auftrag-ohne-befehl)."""
    text = prompt or ""
    if not (BAUWUNSCH.search(text) and SOFTWARE.search(text)) or FRAGE.search(text):
        return None
    if os.path.exists(os.path.join(projekt, ".dev-team", "durchlauf")):
        return None
    return AUFTRAG_LADEN


def spiel_hinweis(prompt, projekt):
    """Probearbeit 24.11.2026: Bei Aufträgen zu einem vorhandenen Spiel („ruckelt“, „stell's online“) lud Claude den
    Skill nie. Liegt ein Ordner spiele/ im Projekt und klingt die Nachricht nach einem Spiel: Erinnerung."""
    if not re.search(r"spiel|game", prompt or "", re.I):
        return None
    d = os.path.abspath(projekt)
    for _ in range(6):
        if os.path.isdir(os.path.join(d, "spiele")):
            return ("Im Projekt liegt ein Ordner spiele/. Für Bauen, Ändern, Reparieren und Veröffentlichen eines "
                    "Browserspiels gilt der Skill dev-team:spiel – lade ihn zuerst (Messen vor dem Ändern, "
                    "arbeit/veroeffentlichen.md, .assetsignore, erst prüfen, dann hochladen).")
        oben = os.path.dirname(d)
        if oben == d:
            break
        d = oben
    return None


def hinweis(prompt, projekt):
    if not re.match(r"\s*/dev-team:auftrag\b", prompt or ""):
        return spiel_hinweis(prompt, projekt) or fach_hinweis(prompt) or bau_hinweis(prompt, projekt)
    w = weiche(prompt)
    if w:
        return w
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
