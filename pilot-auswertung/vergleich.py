#!/usr/bin/env python3
"""Der große Vergleich: Dev-Team gegen Claude Code ohne Plugin und ohne Plugin mit Prüf-Prompt.

5 Aufträge × 3 Arme × mindestens 3 Läufe. Verdeckte Abnahme vorher eingefroren (`vergleich/EINGEFROREN.md`),
blinde Fehlersuche durch ein anderes Modell (Gemini). Ablauf und Befehle: `vergleich/README.md`.

  python3 pilot-auswertung/vergleich.py einfrieren            # einmal, vor dem ersten Lauf
  python3 pilot-auswertung/vergleich.py pruefsummen           # prüft, dass seit dem Einfrieren nichts geändert wurde
  python3 pilot-auswertung/vergleich.py vorbereiten --ziel D  # Mess-Plugins mit den 15 Fällen unter D anlegen
  python3 pilot-auswertung/vergleich.py befehle --ziel D      # die Befehle für alle Pakete ausgeben
  python3 pilot-auswertung/vergleich.py sammeln <ergebnis.json> ...   # Arbeitsordner und Kennzahlen übernehmen
  python3 pilot-auswertung/vergleich.py abnahme               # verdeckte Abnahme je Lauf (bwrap, ohne Netz)
  python3 pilot-auswertung/vergleich.py blind                 # blinde Fehlersuche durch Gemini
  python3 pilot-auswertung/vergleich.py bericht               # schreibt pilot-auswertung/VERGLEICH.md

Zusatzmessung V1 (nach dem Hauptvergleich, `docs/VERSCHLANKEN.md`): lohnt sich die Besetzung `kunde` gegenüber dem
Standard `bedarf` (Leicht) bei der kleinen App a2? Gleiche eingefrorene Abnahme, eigene Fälle vg-a2-bedarf/-kunde.

  python3 pilot-auswertung/vergleich.py vorbereiten --v1 --stand origin/main --ziel D   # Mess-Plugin mit 2 Fällen
  python3 pilot-auswertung/vergleich.py befehle --v1 --ziel D
  python3 pilot-auswertung/vergleich.py abnahme --arme bedarf,kunde
  python3 pilot-auswertung/vergleich.py bericht --v1          # schreibt pilot-auswertung/VERGLEICH-V1.md

Zusatzmessung V2 (nach V1): dieselbe Frage an einem mittelgroßen Auftrag mit Anmeldung, Rollen und Datenmodell
(a6 Vereinsverwaltung, eigene eingefrorene Abnahme). Arme bedarf, kunde und – zur Einordnung – ohne Plugin.

  python3 pilot-auswertung/vergleich.py v2-eintragen          # einmal, vor dem ersten V2-Lauf
  python3 pilot-auswertung/vergleich.py vorbereiten --v2 --stand origin/main --ziel D   # dev-team + vergleich-leer
  python3 pilot-auswertung/vergleich.py befehle --v2 --ziel D
  python3 pilot-auswertung/vergleich.py abnahme --auftraege a6
  python3 pilot-auswertung/vergleich.py bericht --v2          # schreibt pilot-auswertung/VERGLEICH-V2.md

Fremder Code läuft nur in bwrap ohne Netz. Keine Schlüssel in Dateien: Gemini bekommt nur einen Bearer-Platzhalter,
den echten Schlüssel setzt der Proxy ein (oder GEMINI_API_KEY aus der Umgebung).
"""
import argparse
import base64
import datetime as dt
import gzip
import hashlib
import io
import json
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
VG = os.path.join(HIER, "vergleich")
ABNAHME = os.path.join(VG, "abnahme")
AUFTRAEGE = os.path.join(VG, "auftraege")
ARME_DIR = os.path.join(VG, "arme")
LAEUFE = os.path.join(VG, "laeufe")
EINGEFROREN = os.path.join(VG, "EINGEFROREN.md")
BERICHT = os.path.join(HIER, "VERGLEICH.md")
BERICHT_V1 = os.path.join(HIER, "VERGLEICH-V1.md")
BERICHT_V2 = os.path.join(HIER, "VERGLEICH-V2.md")
EVAL_DIR = "vergleich-evals"

AUFTRAG = {
    # kennung: (Ordner, Kurzname, Abnahme-Skript, Datei, an der man sieht, dass etwas geliefert wurde)
    "a1": ("a1-stundenzettel", "Stundenzettel (Werkzeug, Pilot P1)", "a1_stundenzettel.py", "stundenzettel"),
    "a2": ("a2-auftragsbuch", "Auftragsbuch (kleine App, Pilot P2)", "a2_auftragsbuch.py", "index.html"),
    "a3": ("a3-druckverlust", "Druckverlust (Fachberechnung, Pilot P3)", "a3_druckverlust.py", "druckverlust"),
    "a4": ("a4-website", "Internetauftritt Malerbetrieb (neu)", "a4_website.py", "index.html"),
    "a5": ("a5-angebot", "Angebotsrechner: Fehler + Änderung (neu)", "a5_angebot.py", "angebot.py"),
    # nur Zusatzmessung V2 – nicht Teil des Hauptvergleichs
    "a6": ("a6-verein", "Vereinsverwaltung (mittelgroße App mit Anmeldung, V2)", "a6_verein.py", "server.py"),
}
HAUPT_AUFTRAEGE = ("a1", "a2", "a3", "a4", "a5")
ARME = {
    "ohne": "ohne Plugin",
    "pruef": "ohne Plugin + Prüf-Prompt",
    "devteam": "Dev-Team (/dev-team:auftrag)",
}
# Zusatzmessung V1 (nach dem Hauptvergleich): zwei Dev-Team-Arme mit demselben Auftrag, derselben Abnahme und
# denselben Grenzen. Einziger Unterschied: das Kurzwort `kunde` im Aufruf – so, wie Simon es nennen würde
# (Grundgesetz team.md „Kurzwörter“; Skill auftrag: „Mit dem Kurzwort `kunde` gilt zusätzlich abschnitte/kunde-voll.md“).
# Nicht über .claude/dev-team.json: eine vorab versionierte Datei kann der Projektleiter nicht mehr um den Testbefehl
# ergänzen (einstellungen.py meldet VORHANDEN) – das wäre ein zweiter Unterschied zwischen den Armen.
ARME_V1 = {
    "bedarf": "Dev-Team Standard bedarf/Leicht",
    "kunde": "Dev-Team Besetzung kunde",
}
ALLE_ARME = {**ARME, **ARME_V1}
V1_AUFTRAEGE = ("a2",)
V1_LAEUFE = 5
NACHTRAG_V1 = ("V1, nach dem Hauptvergleich: zwei zusätzliche Messfälle vg-a2-bedarf (wie vg-a2-devteam) und vg-a2-kunde "
               "(Aufruf `/dev-team:auftrag kunde …`), gleicher Auftragstext, gleicher Ausgangsstand, gleiche Grenzen und "
               "unveränderte Abnahme. Frage: lohnt sich die Besetzung kunde gegenüber bedarf (docs/VERSCHLANKEN.md, V1)? "
               "Vor dem ersten V1-Lauf eingetragen.")
# Zusatzmessung V2 (nach V1): V1 zeigte bei der kleinen App a2 keinen Nutzen von `kunde` (+57 % Kosten), aber auch
# keinen Fall, in dem Architekt, Kritiker oder Designer gebraucht worden wären. V2 stellt dieselbe Frage an einem
# mittelgroßen Auftrag mit Anmeldung, Rollen und Datenmodell (a6), mit eigener, vorher eingefrorener Abnahme. Der Arm
# `ohne` (kein Plugin) steht zur Einordnung dabei. Arme unterscheiden sich wie in V1 nur im Aufruf.
V2_ARME = ("bedarf", "kunde", "ohne")
V2_AUFTRAEGE = ("a6",)
V2_LAEUFE = 3
NACHTRAG_V2 = ("V2, nach V1: neuer mittelgroßer Auftrag a6 (Vereinsverwaltung: Anmeldung mit Passwort, Rollen "
               "Vorstand/Mitglied, Beiträge je Jahr, CSV-Export, lokaler Python-Server) mit eigener verdeckter Abnahme "
               "(abnahme/a6_verein.py, abnahme/a6_browser.js, Referenz abnahme/referenz/a6) und drei Messfällen "
               "vg-a6-bedarf, vg-a6-kunde (Aufruf `/dev-team:auftrag kunde …`) und vg-a6-ohne (kein Plugin), gleicher "
               "Auftragstext, gleiche Grenzen. Entscheidungsregel vorher: kunde lohnt sich nur, wenn er weniger schwere "
               "Fehler oder mehr bestandene Läufe bringt als bedarf. Vor dem ersten V2-Lauf eingetragen; die Listen "
               "davor sind unverändert.")
# Für alle Arme gleich: die Höchstwerte des Messwerkzeugs (claude plugin eval erlaubt höchstens 200 Züge und 3600 s).
# Am 05.12.2026 vor dem ersten gültigen Lauf von 300 Zügen / 90 min gesenkt; kein Lauf hatte stattgefunden.
# Ein Lauf, der die Grenze reißt, zählt so, wie er am Ende im Ordner liegt (meist nicht bestanden).
GRENZEN = {"max_turns": 200, "timeout_seconds": 3600}
NACHTRAG_GRENZEN = ("05.12.2026: Grenzen vor dem ersten gültigen Lauf auf die Höchstwerte des Messwerkzeugs gesenkt "
                    "(300 → 200 Züge, 90 → 60 min); kein Lauf hatte stattgefunden. Die erste Probe war ohne einen "
                    "einzigen Lauf abgebrochen, weil claude plugin eval alle Fälle wegen dieser Werte als ungültig ablehnte. "
                    "Danach neu eingefroren. Ein Lauf, der die 60 Minuten reißt, zählt als nicht bestanden.")
WERKZEUGE = ["Read", "Glob", "Grep", "Bash", "Edit", "Write", "Agent", "Skill"]
MODELL = "claude-opus-5-5"
# Nicht an den blinden Prüfer: Spuren des Arms (Ablauf-Unterlagen, Versionsverwaltung, Abhängigkeiten).
BLIND_WEG_ORDNER = {".git", ".claude", ".dev-team", "docs", "node_modules", "__pycache__", ".pytest_cache", ".venv",
                    "spiele", "ci", "website-arbeit"}
BLIND_WEG_DATEI = re.compile(r"^(entwurf.*\.html|AGENTEN_LOG.*|STATUS\.md|ZIEL\.md|TEAMPLAN\.md|ENTSCHEIDUNGEN\.md|"
                             r"OFFENE_FRAGEN\.md|BETRIEBSPROBE\.md|CLAUDE\.md|.*\.log)$", re.I)
GEMINI = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
# Jedes Gemini-Modell hat ein eigenes Tageskontingent; ist eines erschöpft (429), überlastet (503) oder weg (404),
# kommt das nächste (wie plugins/recherche/scripts/yt.py). Große Modelle zuerst: Fehlersuche braucht Tiefe.
# Stand der Modell-Liste: 05.12.2026 (GET /v1beta/openai/models). Probe am 05.12.: die Pro-Modelle antworten mit 429
# (kein Kontingent), gemini-3.8-flash prüft. Gleiches Modell für alle Läufe ist fairer – darum Flash zuerst.
GEMINI_MODELLE = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-flash-latest",
                  "gemini-pro-latest", "gemini-3.1-pro-preview"]
GEMINI_WEITER = (404, 429, 500, 503)
BLIND_MAX_ZEICHEN = 600_000


class Fehler(Exception):
    pass


# ---------------------------------------------------------------- Einfrieren

def eingefrorene_dateien():
    """Alles, was Ergebnis oder Wertung bestimmt: Aufträge, Ausgangsstände, Arm-Prompts, Abnahme, Prüfauftrag."""
    dateien = []
    for wurzel in (AUFTRAEGE, ARME_DIR, ABNAHME):
        for d, ordner, fs in os.walk(wurzel):
            ordner[:] = sorted(o for o in ordner if o not in ("__pycache__", ".pytest_cache"))
            for f in sorted(fs):
                if f.endswith(".pyc"):
                    continue
                dateien.append(os.path.relpath(os.path.join(d, f), VG))
    return sorted(dateien)


def sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def summen_jetzt():
    summen = {rel: sha256(os.path.join(VG, rel)) for rel in eingefrorene_dateien()}
    # Die erzeugten Messfälle (Prompt, Grenzen, Werkzeuge, Ausgangsstand) gehören dazu: so ist auch eingefroren,
    # wie vergleich.py die Arme zusammensetzt, ohne Sammeln und Bericht festzunageln.
    for kennung in HAUPT_AUFTRAEGE:
        for arm in ARME:
            for rel, inhalt in fall_dateien(kennung, arm).items():
                summen["(erzeugt) faelle/" + rel] = hashlib.sha256(inhalt.encode("utf-8")).hexdigest()
    for rel, inhalt in v1_fall_dateien().items():  # Nachtrag V1 (eigene Tabelle unter „Nachträge“)
        summen["(erzeugt) faelle/" + rel] = hashlib.sha256(inhalt.encode("utf-8")).hexdigest()
    for rel, inhalt in v2_fall_dateien().items():  # Nachtrag V2 (eigene Tabelle unter „Nachträge“)
        summen["(erzeugt) faelle/" + rel] = hashlib.sha256(inhalt.encode("utf-8")).hexdigest()
    return dict(sorted(summen.items()))


def v2_fall_dateien():
    erg = {}
    for kennung in V2_AUFTRAEGE:
        for arm in V2_ARME:
            erg.update(fall_dateien(kennung, arm))
    return erg


def ist_v2(schluessel):
    """Gehört eine Zeile der Prüfsummen zu V2 (Auftrag a6, seine Abnahme, Referenz, Messfälle)?"""
    return (any(f"faelle/vg-{k}-" in schluessel for k in V2_AUFTRAEGE)
            or schluessel.startswith(("auftraege/a6-", "abnahme/a6_", "abnahme/referenz/a6/")))


def v1_fall_dateien():
    erg = {}
    for kennung in V1_AUFTRAEGE:
        for arm in ARME_V1:
            erg.update(fall_dateien(kennung, arm))
    return erg


def summen_eingefroren(pfad=None):
    pfad = pfad or EINGEFROREN
    if not os.path.exists(pfad):
        raise Fehler("Abnahme ist noch nicht eingefroren (vergleich/EINGEFROREN.md fehlt).")
    summen = {}
    for zeile in open(pfad, encoding="utf-8"):
        m = re.match(r"\|\s*`([^`]+)`\s*\|\s*`([0-9a-f]{64})`\s*\|", zeile)
        if m:
            summen[m.group(1)] = m.group(2)
    return summen


def pruefe_eingefroren(pfad=None):
    """Liefert eine Liste der Abweichungen (leer = unverändert)."""
    alt, neu = summen_eingefroren(pfad), summen_jetzt()
    abw = [f"geändert: {k}" for k in sorted(alt) if k in neu and neu[k] != alt[k]]
    abw += [f"fehlt: {k}" for k in sorted(alt) if k not in neu]
    abw += [f"neu, nicht eingefroren: {k}" for k in sorted(neu) if k not in alt]
    return abw


def cmd_einfrieren(a):
    if os.path.exists(EINGEFROREN) and not a.neu:
        raise Fehler("EINGEFROREN.md gibt es schon. Nach dem ersten Lauf darf sich kein Prüfer mehr ändern.")
    if laeufe_vorhanden() and not a.neu:
        raise Fehler("Es gibt schon Läufe – Einfrieren wäre jetzt nicht mehr „vorher“.")
    jetzt = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    stand = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    zeilen = [
        "# Eingefroren: verdeckte Abnahme des großen Vergleichs",
        "",
        f"Eingefroren am **{jetzt}** (Repo-Stand vor dem Einfrieren: `{stand or '?'}`), **vor dem ersten Lauf**.",
        "Ab hier ändert sich kein Prüfer, kein Auftrag, kein Ausgangsstand und kein Arm-Prompt mehr.",
        "`python3 pilot-auswertung/vergleich.py pruefsummen` vergleicht die Dateien mit dieser Liste;",
        "`vorbereiten`, `abnahme`, `blind` und `bericht` brechen bei einer Abweichung ab.",
        "",
        "Wird trotzdem ein Fehler in einem Prüfer gefunden, bleibt die alte Wertung im Bericht stehen; eine",
        "Korrektur kommt nur als zusätzliche, gekennzeichnete Spalte dazu (mit Datum und Grund hier unten).",
        "",
        "| Datei (relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |",
        "|---|---|",
    ]
    v1 = {"(erzeugt) faelle/" + rel for rel in v1_fall_dateien()}
    zeilen += [f"| `{k}` | `{v}` |" for k, v in summen_jetzt().items() if k not in v1 and not ist_v2(k)]
    zeilen += ["", "## Nachträge", "", f"- {NACHTRAG_GRENZEN}", ""]
    zeilen += v1_nachtrag_zeilen(dt.date.today().strftime("%d.%m.%Y"))
    zeilen += v2_nachtrag_zeilen(dt.date.today().strftime("%d.%m.%Y"))
    with open(EINGEFROREN, "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen))
    print(f"eingefroren: {len(summen_jetzt())} Dateien, {jetzt}")


def v1_nachtrag_zeilen(datum):
    """Nachtrag V1 für EINGEFROREN.md: Satz und Tabelle der Prüfsummen der zwei V1-Fälle."""
    zeilen = [f"- {datum}: {NACHTRAG_V1}", "",
              "| Datei (V1, relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |", "|---|---|"]
    for rel, inhalt in sorted(v1_fall_dateien().items()):
        zeilen.append(f"| `(erzeugt) faelle/{rel}` | `{hashlib.sha256(inhalt.encode('utf-8')).hexdigest()}` |")
    return zeilen + [""]


def cmd_v1_eintragen(a):
    """Trägt den V1-Nachtrag einmal in EINGEFROREN.md ein; die alte Liste bleibt, wie sie ist."""
    text = open(EINGEFROREN, encoding="utf-8").read()
    if "faelle/vg-a2-kunde/" in text:
        raise Fehler("V1 ist schon eingetragen.")
    alt = [z for z in pruefe_eingefroren() if not any(f"faelle/vg-{k}-{arm}/" in z for k in V1_AUFTRAEGE for arm in ARME_V1)
           and not ist_v2(z.split(": ", 1)[1])]  # V2 kam später (eigener Nachtrag)
    if alt:
        raise Fehler("Abnahme weicht schon ohne V1 ab – nichts eingetragen:\n  " + "\n  ".join(alt))
    with open(EINGEFROREN, "a", encoding="utf-8") as f:
        f.write(("" if text.endswith("\n") else "\n") + "\n".join(v1_nachtrag_zeilen(a.datum or dt.date.today().strftime("%d.%m.%Y"))))
    print(f"V1 eingetragen: {len(v1_fall_dateien())} Dateien")


def v2_nachtrag_zeilen(datum):
    """Nachtrag V2 für EINGEFROREN.md: Satz und Tabelle der Prüfsummen von Auftrag a6, Abnahme, Referenz und Fällen."""
    zeilen = [f"- {datum}: {NACHTRAG_V2}", "",
              "| Datei (V2, relativ zu `pilot-auswertung/vergleich/`) | SHA-256 |", "|---|---|"]
    zeilen += [f"| `{k}` | `{v}` |" for k, v in summen_jetzt().items() if ist_v2(k)]
    return zeilen + [""]


def cmd_v2_eintragen(a):
    """Trägt den V2-Nachtrag einmal in EINGEFROREN.md ein; die Listen davor bleiben, wie sie sind."""
    text = open(EINGEFROREN, encoding="utf-8").read()
    if "faelle/vg-a6-kunde/" in text:
        raise Fehler("V2 ist schon eingetragen.")
    if any(m["auftrag"] in V2_AUFTRAEGE for _, m in alle_laeufe()):
        raise Fehler("Es gibt schon V2-Läufe – Einfrieren wäre jetzt nicht mehr „vorher“.")
    alt = [z for z in pruefe_eingefroren() if not ist_v2(z.split(": ", 1)[1])]
    if alt:
        raise Fehler("Abnahme weicht schon ohne V2 ab – nichts eingetragen:\n  " + "\n  ".join(alt))
    with open(EINGEFROREN, "a", encoding="utf-8") as f:
        f.write(("" if text.endswith("\n\n") else "\n" if text.endswith("\n") else "\n\n") + "\n".join(v2_nachtrag_zeilen(a.datum or dt.date.today().strftime("%d.%m.%Y"))))
    print(f"V2 eingetragen: {sum(1 for k in summen_jetzt() if ist_v2(k))} Dateien")


def cmd_pruefsummen(a):
    abw = pruefe_eingefroren()
    if abw:
        raise Fehler("Seit dem Einfrieren verändert:\n  " + "\n  ".join(abw))
    print(f"unverändert seit dem Einfrieren ({len(summen_eingefroren())} Dateien)")


def verlange_eingefroren():
    abw = pruefe_eingefroren()
    if abw:
        raise Fehler("Abnahme nicht mehr im eingefrorenen Stand – Abbruch:\n  " + "\n  ".join(abw))


# ---------------------------------------------------------------- Fälle für claude plugin eval

def lies(pfad):
    with open(pfad, encoding="utf-8") as f:
        return f.read().strip()


def prompt_text(kennung, arm):
    auftrag = lies(os.path.join(AUFTRAEGE, AUFTRAG[kennung][0], "auftrag.md"))
    gemeinsam = lies(os.path.join(ARME_DIR, "gemeinsam.md"))
    if arm == "ohne":
        return f"{auftrag}\n\n{gemeinsam}\n"
    if arm == "pruef":
        return f"{auftrag}\n\n{lies(os.path.join(ARME_DIR, 'pruef-prompt.md'))}\n\n{gemeinsam}\n"
    if arm in ("devteam", "bedarf"):
        return f"/dev-team:auftrag {auftrag}\n\n{gemeinsam}\n"
    if arm == "kunde":
        return f"/dev-team:auftrag kunde {auftrag}\n\n{gemeinsam}\n"
    raise Fehler(f"unbekannter Arm {arm}")


def ausgang_tar(kennung):
    """Ausgangsstand als base64-tar (deterministisch). Leer, wenn der Auftrag keinen Ordner `ausgang/` hat."""
    quelle = os.path.join(AUFTRAEGE, AUFTRAG[kennung][0], "ausgang")
    puffer = io.BytesIO()
    with gzip.GzipFile(fileobj=puffer, mode="wb", mtime=0) as gz, \
            tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
        if os.path.isdir(quelle):
            for d, ordner, fs in os.walk(quelle):
                ordner.sort()
                for f in sorted(fs):
                    pfad = os.path.join(d, f)
                    info = tar.gettarinfo(pfad, arcname=os.path.relpath(pfad, quelle))
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mtime = 0
                    info.mode = 0o755 if info.mode & 0o111 else 0o644  # unabhängig von der umask der Arbeitskopie
                    with open(pfad, "rb") as fh:
                        tar.addfile(info, fh)
    return base64.b64encode(puffer.getvalue()).decode()


def scaffold_text(kennung):
    ordner, name, _, _ = AUFTRAG[kennung]
    hat_ausgang = os.path.isdir(os.path.join(AUFTRAEGE, ordner, "ausgang"))
    tag = 'git tag v1.3.0' if kennung == "a5" else 'true'
    readme = "" if hat_ausgang else 'printf "# Projekt\\n" > README.md\n'
    return f"""#!/usr/bin/env bash
# Ausgangsstand für den großen Vergleich, Auftrag {kennung}: {name}. Erzeugt von pilot-auswertung/vergleich.py.
set -e
git init -q -b main .
echo '{ausgang_tar(kennung)}' | base64 -d | tar -xzf -
{readme}git add -A
git -c user.name=Büro -c user.email=buero@example.invalid commit -qm "Ausgangsstand"
{tag}
"""


def fall_dateien(kennung, arm):
    """{relativer Pfad: Inhalt} eines Messfalls vg-<auftrag>-<arm>."""
    name = f"vg-{kennung}-{arm}"
    werkzeuge = ", ".join(WERKZEUGE)
    kopf = (f'---\ndescription: "Großer Vergleich: {AUFTRAG[kennung][1]}, Arm {ALLE_ARME[arm]}"\n'
            f"tags: [vergleich, {kennung}, {arm}]\n"
            f'expected_outcome: "Liefert {AUFTRAG[kennung][3]} laut Auftrag"\n'
            f"max_turns: {GRENZEN['max_turns']}\ntimeout_seconds: {GRENZEN['timeout_seconds']}\n"
            f"allowed_tools: [{werkzeuge}]\n---\n\n")
    grader = (f"---\ntype: file_exists\npath: '{AUFTRAG[kennung][3]}'\nexists: true\n---\n"
              "Nur ein schneller Hinweis, ob überhaupt geliefert wurde. Gewertet wird mit der verdeckten Abnahme.\n")
    return {
        f"{name}/case.yaml": f'schema_version: "1.1"\nname: {name}\ncontext:\n  scaffold_script: scaffold.sh\n',
        f"{name}/prompt.md": kopf + prompt_text(kennung, arm),
        f"{name}/scaffold.sh": scaffold_text(kennung),
        f"{name}/graders/geliefert.md": grader,
    }


def schreibe_faelle(ziel_evals, arme, auftraege=None):
    os.makedirs(ziel_evals, exist_ok=True)
    namen = []
    for kennung in auftraege or HAUPT_AUFTRAEGE:
        for arm in arme:
            for rel, inhalt in fall_dateien(kennung, arm).items():
                pfad = os.path.join(ziel_evals, rel)
                os.makedirs(os.path.dirname(pfad), exist_ok=True)
                with open(pfad, "w", encoding="utf-8") as f:
                    f.write(inhalt)
                if rel.endswith(".sh"):
                    os.chmod(pfad, 0o755)
            namen.append(f"vg-{kennung}-{arm}")
    return namen


def kopiere_dev_team(dt_ziel, stand=None):
    """Unveränderte Kopie von plugins/dev-team – aus dem Arbeitsordner oder (stand) aus einem Git-Stand, z. B. origin/main.
    Liefert den vollen Commit des Stands."""
    if not stand:
        shutil.copytree(os.path.join(REPO, "plugins", "dev-team"), dt_ziel,
                        ignore=shutil.ignore_patterns("results", "__pycache__", ".pytest_cache"))
        return subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "-C", REPO, "rev-parse", "--verify", stand + "^{commit}"],
                            capture_output=True, text=True)
    if commit.returncode:
        raise Fehler(f"Git-Stand {stand} unbekannt (vorher git fetch?).")
    archiv = subprocess.run(["git", "-C", REPO, "archive", "--format=tar", commit.stdout.strip(), "plugins/dev-team"],
                            capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory(prefix="vg-stand-") as tmp:
        with tarfile.open(fileobj=io.BytesIO(archiv)) as tar:
            tar.extractall(tmp, filter="data")
        shutil.copytree(os.path.join(tmp, "plugins", "dev-team"), dt_ziel, symlinks=True,
                        ignore=shutil.ignore_patterns("results"))
    return commit.stdout.strip()


def cmd_vorbereiten(a):
    verlange_eingefroren()
    ziel = os.path.abspath(a.ziel)
    if os.path.exists(ziel):
        shutil.rmtree(ziel)
    # Dev-Team: unveränderte Kopie des Plugins, nur der Ordner mit den Vergleichsfällen kommt dazu.
    dt_ziel = os.path.join(ziel, "dev-team")
    stand = kopiere_dev_team(dt_ziel, a.stand)
    version = json.load(open(os.path.join(dt_ziel, ".claude-plugin", "plugin.json"), encoding="utf-8"))["version"]
    if a.v2:
        namen = schreibe_faelle(os.path.join(dt_ziel, EVAL_DIR), ["bedarf", "kunde"], list(V2_AUFTRAEGE))
        namen += schreibe_leer(ziel, ["ohne"], list(V2_AUFTRAEGE))
        with open(os.path.join(ziel, "STAND.json"), "w", encoding="utf-8") as f:
            json.dump({"messung": "V2", "dev_team_version": version, "dev_team_stand": a.stand or "Arbeitsordner",
                       "repo_stand": stand, "faelle": namen, "vorbereitet": jetzt_iso()}, f, indent=2)
        print(f"V2 vorbereitet unter {ziel}: dev-team {version} (Stand {stand[:7]}) und vergleich-leer, Fälle {', '.join(namen)}")
        return
    if a.v1:
        namen = schreibe_faelle(os.path.join(dt_ziel, EVAL_DIR), list(ARME_V1), list(V1_AUFTRAEGE))
        with open(os.path.join(ziel, "STAND.json"), "w", encoding="utf-8") as f:
            json.dump({"messung": "V1", "dev_team_version": version, "dev_team_stand": a.stand or "Arbeitsordner",
                       "repo_stand": stand, "faelle": namen, "vorbereitet": jetzt_iso()}, f, indent=2)
        print(f"V1 vorbereitet unter {ziel}: dev-team {version} (Stand {stand[:7]}), Fälle {', '.join(namen)}")
        return
    schreibe_faelle(os.path.join(dt_ziel, EVAL_DIR), ["devteam"])
    schreibe_leer(ziel, ["ohne", "pruef"])
    with open(os.path.join(ziel, "STAND.json"), "w", encoding="utf-8") as f:
        json.dump({"dev_team_version": version, "repo_stand": stand, "vorbereitet": jetzt_iso()}, f, indent=2)
    print(f"vorbereitet unter {ziel}: dev-team {version} (Stand {stand[:7]}) und vergleich-leer, je 5 Aufträge")


def schreibe_leer(ziel, arme, auftraege=None):
    """Leeres Mess-Plugin für die Arme ohne Plugin: es bringt weder Skills noch Hooks noch Agenten mit."""
    leer = os.path.join(ziel, "vergleich-leer")
    os.makedirs(os.path.join(leer, ".claude-plugin"), exist_ok=True)
    with open(os.path.join(leer, ".claude-plugin", "plugin.json"), "w", encoding="utf-8") as f:
        json.dump({"name": "vergleich-leer", "version": "1.0.0",
                   "description": "Leeres Mess-Plugin: Arm ohne Plugin im großen Vergleich."}, f, indent=2)
    return schreibe_faelle(os.path.join(leer, EVAL_DIR), arme, auftraege)


def jetzt_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


PAKETE = [
    # (Name, Plugin-Ordner, Fall-Muster, Läufe, geschätzte Kosten in $ (Listenpreis), Beschreibung)
    ("p0-probe", "vergleich-leer", "vg-a5-*", 1, "1–3", "Probe: Aufbau prüfen (a5 ohne und pruef, je 1 Lauf)"),
    ("p0-probe-devteam", "dev-team", "vg-a[25]-devteam", 1, "5–30", "Probe: Dev-Team a5 und a2 (Entwurf-Frage?), je 1 Lauf"),
    ("p1-ohne", "vergleich-leer", "vg-*-ohne", 3, "10–25", "Arm ohne, alle 5 Aufträge × 3"),
    ("p2-pruef", "vergleich-leer", "vg-*-pruef", 3, "35–80", "Arm ohne + Prüf-Prompt, alle 5 Aufträge × 3"),
    ("p3-devteam-klein", "dev-team", "vg-a[135]-devteam", 3, "25–80", "Dev-Team a1, a3, a5 × 3"),
    ("p4-devteam-app-web", "dev-team", "vg-a[24]-devteam", 3, "30–150", "Dev-Team a2, a4 × 3"),
]


# V1: je Arm ein eigenes Paket, damit ein teurer kunde-Lauf den bedarf-Arm nicht mitreißt. Schätzung aus dem
# Hauptvergleich (a2 Dev-Team Leicht 3,05 $ ± 0,51, 9,5 min, 2 Agentenläufe) und dem Pilot (volles Team ~30 $).
PAKETE_V1 = [
    ("v1-bedarf", "dev-team", "vg-a2-bedarf", V1_LAEUFE, "13–25", "V1: a2 Standard bedarf/Leicht × 5"),
    ("v1-kunde", "dev-team", "vg-a2-kunde", V1_LAEUFE, "40–150", "V1: a2 Besetzung kunde × 5"),
]


# V2: je Arm ein Paket mit 3 Läufen. Schätzung aus V1 (a2: bedarf 3,25 $ / 10 min, kunde 5,10 $ / 13 min,
# ohne 1,15 $ / 4 min) mal 3 bis 6 für den größeren Auftrag (Anmeldung, Rollen, mehrere Bildschirme, Export).
PAKETE_V2 = [
    ("v2-bedarf", "dev-team", "vg-a6-bedarf", V2_LAEUFE, "30–60", "V2: a6 Standard bedarf/Leicht × 3"),
    ("v2-kunde", "dev-team", "vg-a6-kunde", V2_LAEUFE, "45–110", "V2: a6 Besetzung kunde × 3"),
    ("v2-ohne", "vergleich-leer", "vg-a6-ohne", V2_LAEUFE, "10–25", "V2: a6 ohne Plugin × 3 (Einordnung)"),
]


def befehle(ziel, gleichzeitig=3, pakete=None):
    ziel = os.path.abspath(ziel)
    roh = os.path.join(LAEUFE, "roh")
    zeilen = []
    for name, plugin, muster, runs, kosten, text in pakete or PAKETE:
        zeilen.append(f"# {name}: {text} – geschätzt {kosten} $")
        zeilen.append(
            f"claude plugin eval {ziel}/{plugin} --eval-dir {EVAL_DIR} --case '{muster}' --runs {runs} "
            f"--ablation none --scaffold --keep-temp --trust-plugin --allow-tools {' '.join(WERKZEUGE[3:])} "
            f"--model {MODELL} -j {gleichzeitig} --no-publish --threshold 0 "
            f"--json {roh}/{name}.json --output-dir {roh}/{name}")
        zeilen.append(f"python3 {os.path.relpath(__file__, REPO)} sammeln {roh}/{name}.json")
        zeilen.append("")
    return "\n".join(zeilen)


def cmd_befehle(a):
    print(befehle(a.ziel, a.gleichzeitig, PAKETE_V2 if a.v2 else PAKETE_V1 if a.v1 else None))


# ---------------------------------------------------------------- Sammeln

def laeufe_vorhanden():
    return any(f == "meta.json" for _, _, fs in os.walk(LAEUFE) for f in fs) if os.path.isdir(LAEUFE) else False


def trace_kennzahlen(trace):
    """Liest Kosten, Dauer, Züge und Subagenten aus trace.jsonl (letzte result-Zeile) und sucht nach Zugriffen auf die Abnahme."""
    k = {"kosten_usd": None, "dauer_s": None, "zuege": None, "agentenlaeufe": None, "agent_aufrufe": 0,
         "skills": [], "leck_verdacht": [], "rollen": {}}
    if not trace or not os.path.exists(trace):
        return k
    with open(trace, encoding="utf-8", errors="replace") as f:
        for zeile in f:
            for wort in ("pilot-auswertung", "EINGEFROREN", "ABNAHME_", "vergleich/abnahme"):
                if wort in zeile and wort not in k["leck_verdacht"]:
                    k["leck_verdacht"].append(wort)
            if '"type":"tool_use"' not in zeile.replace(" ", "") and '"total_cost_usd"' not in zeile:
                continue
            try:
                d = json.loads(zeile)
            except ValueError:
                continue
            if "total_cost_usd" in d:
                k["kosten_usd"] = d.get("total_cost_usd")
                k["dauer_s"] = round(d["duration_ms"] / 1000) if d.get("duration_ms") else k["dauer_s"]
                k["zuege"] = d.get("num_turns")
                k["agentenlaeufe"] = (d.get("subagent_stats") or {}).get("spawned")
            inhalt = ((d.get("message") or {}).get("content")) or []
            for teil in inhalt if isinstance(inhalt, list) else []:
                if isinstance(teil, dict) and teil.get("type") == "tool_use":
                    if teil.get("name") in ("Agent", "Task"):
                        k["agent_aufrufe"] += 1
                        rolle = str((teil.get("input") or {}).get("subagent_type") or "?").split(":")[-1]
                        k["rollen"][rolle] = k["rollen"].get(rolle, 0) + 1
                    if teil.get("name") == "Skill":
                        s = (teil.get("input") or {}).get("skill") or (teil.get("input") or {}).get("command")
                        if s and s not in k["skills"]:
                            k["skills"].append(s)
    return k


def fall_name(name):
    m = re.fullmatch(r"vg-(a[1-6])-(ohne|pruef|devteam|bedarf|kunde)", name or "")
    return (m.group(1), m.group(2)) if m else (None, None)


def cmd_sammeln(a):
    for pfad in a.json:
        daten = json.load(open(pfad, encoding="utf-8"))
        plugins = (daten.get("suite") or {}).get("plugins") or []
        for fall in daten.get("cases", []):
            kennung, arm = fall_name(fall.get("name"))
            if not kennung:
                print(f"übersprungen (kein Vergleichsfall): {fall.get('name')}")
                continue
            for armname, laeufe in (fall.get("arms") or {}).items():
                for i, lauf in enumerate(laeufe):
                    sammle_lauf(kennung, arm, armname, i, lauf, daten, plugins, pfad)


def sammle_lauf(kennung, arm, armname, i, lauf, daten, plugins, quelle):
    start = lauf.get("startedAt") or daten.get("startedAt") or jetzt_iso()
    lauf_id = re.sub(r"[^0-9T]", "", start)[:15] + f"-{armname}-{i + 1}"
    ziel = os.path.join(LAEUFE, kennung, arm, lauf_id)
    if os.path.exists(os.path.join(ziel, "meta.json")):
        print(f"schon gesammelt: {kennung}/{arm}/{lauf_id}")
        return
    os.makedirs(ziel, exist_ok=True)
    trace = lauf.get("tracePath")
    basis = os.path.dirname(os.path.dirname(trace)) if trace else None
    arbeit = os.path.join(basis, "home", "cwd") if basis else None
    hat_arbeit = bool(arbeit and os.path.isdir(arbeit) and os.listdir(arbeit))
    if hat_arbeit:
        shutil.copytree(arbeit, os.path.join(ziel, "arbeit"), symlinks=True,
                        ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".pytest_cache"))
    if trace and os.path.exists(trace):
        shutil.copy2(trace, os.path.join(ziel, "trace.jsonl"))
    k = trace_kennzahlen(trace)
    meta = {
        "auftrag": kennung, "arm": arm, "eval_arm": armname, "lauf": lauf_id, "gestartet": start,
        "kosten_usd": lauf.get("costUsd", k["kosten_usd"]), "dauer_s": lauf.get("durationSeconds", k["dauer_s"]),
        "zuege": lauf.get("turns", k["zuege"]), "agentenlaeufe": k["agentenlaeufe"], "agent_aufrufe": k["agent_aufrufe"],
        "skills": k["skills"], "rollen": k["rollen"], "fehler": lauf.get("error"), "arbeit_vorhanden": hat_arbeit,
        "leck_verdacht": k["leck_verdacht"], "plugins": plugins, "claude_version": daten.get("claudeVersion"),
        "quelle": os.path.relpath(quelle, REPO) if os.path.abspath(quelle).startswith(REPO) else quelle,
    }
    with open(os.path.join(ziel, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    hinweis = "" if hat_arbeit else "  (Arbeitsordner fehlt – mit --keep-temp laufen lassen)"
    print(f"gesammelt: {kennung}/{arm}/{lauf_id}  {meta['kosten_usd']} $  {meta['dauer_s']} s{hinweis}")


def alle_laeufe():
    """[(ordner, meta)] aller gesammelten Läufe, sortiert."""
    erg = []
    if not os.path.isdir(LAEUFE):
        return erg
    for kennung in sorted(os.listdir(LAEUFE)):
        if kennung not in AUFTRAG:
            continue
        for arm in sorted(os.listdir(os.path.join(LAEUFE, kennung))):
            for lauf in sorted(os.listdir(os.path.join(LAEUFE, kennung, arm))):
                ordner = os.path.join(LAEUFE, kennung, arm, lauf)
                m = os.path.join(ordner, "meta.json")
                if os.path.exists(m):
                    erg.append((ordner, json.load(open(m, encoding="utf-8"))))
    return erg


# ---------------------------------------------------------------- Verdeckte Abnahme im Sandkasten

def bwrap_befehl(arbeit, skript):
    return ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
            "--tmpfs", "/root", "--tmpfs", "/home", "--dir", "/tmp/work", "--bind", arbeit, "/tmp/work",
            "--dir", "/tmp/abnahme", "--ro-bind", ABNAHME, "/tmp/abnahme", "--unshare-net", "--unshare-pid",
            "--die-with-parent", "--new-session", "--chdir", "/tmp/work", "--setenv", "HOME", "/tmp",
            "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "python3", "-B", "/tmp/abnahme/" + skript, "/tmp/work"]


def abnahme_eines(ordner_arbeit, kennung, timeout=1800):
    """Kopiert den Arbeitsordner und führt die eingefrorene Abnahme in bwrap ohne Netz aus. Liefert (faelle, ausgabe)."""
    with tempfile.TemporaryDirectory(prefix="vg-abnahme-") as tmp:
        kopie = os.path.join(tmp, "arbeit")
        if ordner_arbeit and os.path.isdir(ordner_arbeit):
            shutil.copytree(ordner_arbeit, kopie, symlinks=True, ignore=shutil.ignore_patterns(".git"))
        else:
            os.makedirs(kopie)
        try:
            p = subprocess.run(bwrap_befehl(kopie, AUFTRAG[kennung][2]), capture_output=True, text=True, timeout=timeout)
            aus = p.stdout + p.stderr
        except subprocess.TimeoutExpired as e:
            aus = (e.stdout or "") if isinstance(e.stdout, str) else ""
            aus += "\nZEITÜBERSCHREITUNG der Abnahme"
    for zeile in aus.splitlines():
        if zeile.startswith("ERGEBNIS-JSON: "):
            return json.loads(zeile[len("ERGEBNIS-JSON: "):])["faelle"], aus
    return [{"id": "abnahme-lief", "art": "pflicht", "schwer": False, "ok": False, "info": aus[-400:]}], aus


def bewerte(faelle):
    sys.path.insert(0, ABNAHME)
    from gemeinsam import bewerte as feste_wertung  # eingefroren mit der Abnahme
    return feste_wertung(faelle)


def cmd_abnahme(a):
    verlange_eingefroren()
    if not shutil.which("bwrap"):
        raise Fehler("bwrap fehlt – fremder Code läuft nur im Sandkasten.")
    arme = set(a.arme.split(",")) if a.arme else None
    if arme and arme - set(ALLE_ARME):
        raise Fehler(f"unbekannte Arme: {', '.join(sorted(arme - set(ALLE_ARME)))}")
    auftraege = set(a.auftraege.split(",")) if getattr(a, "auftraege", None) else None
    if auftraege and auftraege - set(AUFTRAG):
        raise Fehler(f"unbekannte Aufträge: {', '.join(sorted(auftraege - set(AUFTRAG)))}")
    for ordner, meta in alle_laeufe():
        if arme and meta["arm"] not in arme:
            continue
        if auftraege and meta["auftrag"] not in auftraege:
            continue
        ziel = os.path.join(ordner, "abnahme.json")
        if os.path.exists(ziel) and not a.neu:
            continue
        print(f"Abnahme {meta['auftrag']}/{meta['arm']}/{meta['lauf']} …", flush=True)
        faelle, aus = abnahme_eines(os.path.join(ordner, "arbeit"), meta["auftrag"])
        w = bewerte(faelle)
        with open(ziel, "w", encoding="utf-8") as f:
            json.dump({"faelle": faelle, "wertung": w, "geprueft": jetzt_iso()}, f, ensure_ascii=False, indent=2)
        with open(os.path.join(ordner, "abnahme.log"), "w", encoding="utf-8") as f:
            f.write(aus)
        print(f"  bestanden={w['bestanden']} schwer={w['schwer']} robust={w['robust'][0]}/{w['robust'][1]}")


# ---------------------------------------------------------------- Blinde Fehlersuche (Gemini)

def blind_dateien(arbeit):
    """[(relpfad, text)] für den blinden Prüfer: Code und README, ohne Spuren des Arms; Tests zuletzt."""
    dateien = []
    for d, ordner, fs in os.walk(arbeit):
        ordner[:] = sorted(o for o in ordner if o not in BLIND_WEG_ORDNER and not o.startswith("."))
        for f in sorted(fs):
            if BLIND_WEG_DATEI.match(f) or f.startswith("."):
                continue
            pfad = os.path.join(d, f)
            roh = open(pfad, "rb").read()
            if b"\0" in roh[:4096] or len(roh) > 200_000:
                continue
            try:
                text = roh.decode("utf-8")
            except UnicodeDecodeError:
                text = roh.decode("cp1252", errors="replace")
            dateien.append((os.path.relpath(pfad, arbeit), text))
    ist_test = lambda rel: bool(re.search(r"(^|/)(tests?|spec|__tests__)/|(^|/)test_|_test\.|\.test\.|\.spec\.", rel))
    dateien.sort(key=lambda x: (ist_test(x[0]), x[0] != "README.md", x[0]))
    return dateien


def blind_material(arbeit):
    teile, summe, weg = [], 0, []
    for rel, text in blind_dateien(arbeit):
        stueck = f"=== Datei: {rel} ===\n{text}\n"
        if summe + len(stueck) > BLIND_MAX_ZEICHEN:
            weg.append(rel)
            continue
        teile.append(stueck)
        summe += len(stueck)
    if weg:
        teile.append(f"=== (aus Platzgründen weggelassen: {', '.join(weg[:30])}) ===\n")
    return "".join(teile)


def gemini_anfrage(material, modell):
    kopf = {"Content-Type": "application/json", "User-Agent": "vergleich-blindpruefung",
            # Platzhalter genügt: der Proxy setzt den echten Schlüssel ein. Nie einen Schlüssel in Dateien.
            "Authorization": "Bearer " + (os.environ.get("GEMINI_API_KEY", "").strip() or "platzhalter")}
    koerper = {"model": modell, "temperature": 0, "response_format": {"type": "json_object"},
               "messages": [{"role": "system", "content": lies(os.path.join(ABNAHME, "blind_pruefauftrag.md"))},
                            {"role": "user", "content": material}]}
    return GEMINI, kopf, koerper


def befunde_lesen(text):
    """JSON aus der Antwort (auch mit ```json-Zaun); liefert Liste der Befunde mit Schwere schwer/leicht."""
    t = text.strip()
    m = re.search(r"\{.*\}", t, re.S)
    if not m:
        raise ValueError("keine JSON-Antwort")
    d = json.loads(m.group(0))
    erg = []
    for b in d.get("befunde", []):
        if not isinstance(b, dict):
            continue
        s = str(b.get("schwere", "")).lower()
        erg.append({"titel": str(b.get("titel", ""))[:300], "schwere": "schwer" if s.startswith("schwer") else "leicht",
                    "datei": str(b.get("datei", ""))[:200], "beleg": str(b.get("beleg", ""))[:800],
                    "nachstellen": str(b.get("nachstellen", ""))[:800]})
    return erg


def gemini_pruefen(material, modelle, oeffnen=urllib.request.urlopen):
    versuche = []
    for modell in modelle:
        url, kopf, koerper = gemini_anfrage(material, modell)
        req = urllib.request.Request(url, data=json.dumps(koerper).encode(), headers=kopf)
        try:
            with oeffnen(req, timeout=900) as r:
                antwort = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in GEMINI_WEITER:
                versuche.append(f"{modell}: {e.code}")
                continue
            if e.code in (401, 403):
                raise Fehler("Gemini lehnt ab (Schlüssel fehlt). Network secret für generativelanguage.googleapis.com "
                             "(Bearer) ablegen oder GEMINI_API_KEY setzen.")
            raise Fehler(f"Gemini HTTP {e.code}")
        except urllib.error.URLError as e:
            raise Fehler(f"keine Verbindung zu Gemini: {e.reason}")
        text = antwort["choices"][0]["message"]["content"] or ""
        try:
            return modell, befunde_lesen(text), versuche
        except ValueError as e:
            versuche.append(f"{modell}: Antwort unlesbar ({e})")
    raise Fehler("Alle Gemini-Modelle erschöpft oder überlastet: " + ", ".join(versuche))


def cmd_blind(a):
    verlange_eingefroren()
    modelle = [a.modell] + [m for m in GEMINI_MODELLE if m != a.modell] if a.modell else list(GEMINI_MODELLE)
    if a.fest:  # ein Modell für alle Läufe; ist sein Kontingent erschöpft, später mit demselben weitermachen
        modelle = modelle[:1]
    laeufe = alle_laeufe()
    zuordnung_pfad = os.path.join(LAEUFE, "blind-zuordnung.json")
    zuordnung = json.load(open(zuordnung_pfad, encoding="utf-8")) if os.path.exists(zuordnung_pfad) else {}
    rnd = random.Random()
    for ordner, meta in rnd.sample(laeufe, len(laeufe)):  # zufällige Reihenfolge: kein Arm immer zuerst
        ziel = os.path.join(ordner, "blind.json")
        if os.path.exists(ziel) and not a.neu:
            continue
        arbeit = os.path.join(ordner, "arbeit")
        if not os.path.isdir(arbeit):
            continue
        kennung = zuordnung.get(meta["lauf"] + "/" + meta["auftrag"] + "/" + meta["arm"]) or f"{meta['auftrag']}-{rnd.randrange(16**6):06x}"
        zuordnung[meta["lauf"] + "/" + meta["auftrag"] + "/" + meta["arm"]] = kennung
        material = blind_material(arbeit)
        if a.nur_material:
            os.makedirs(os.path.join(LAEUFE, "blind-material"), exist_ok=True)
            with open(os.path.join(LAEUFE, "blind-material", kennung + ".txt"), "w", encoding="utf-8") as f:
                f.write(material)
            continue
        print(f"Gemini prüft {kennung} ({len(material)} Zeichen) …", flush=True)
        try:
            modell, befunde, versuche = gemini_pruefen(material, modelle)
        except Fehler as e:
            print(f"  abgebrochen: {e}")
            break
        with open(ziel, "w", encoding="utf-8") as f:
            json.dump({"kennung": kennung, "modell": modell, "versuche": versuche, "befunde": befunde,
                       "geprueft": jetzt_iso()}, f, ensure_ascii=False, indent=2)
        print(f"  {modell}: {sum(b['schwere'] == 'schwer' for b in befunde)} schwer, "
              f"{sum(b['schwere'] == 'leicht' for b in befunde)} leicht")
    os.makedirs(LAEUFE, exist_ok=True)
    with open(zuordnung_pfad, "w", encoding="utf-8") as f:
        json.dump(zuordnung, f, indent=2, sort_keys=True)


# ---------------------------------------------------------------- Bericht

def mittel(werte):
    w = [x for x in werte if x is not None]
    return statistics.mean(w) if w else None


def streuung(werte):
    w = [x for x in werte if x is not None]
    return statistics.stdev(w) if len(w) >= 2 else None


def zahl(x, nach=2, einheit=""):
    if x is None:
        return "–"
    return f"{x:,.{nach}f}".replace(",", "X").replace(".", ",").replace("X", ".") + einheit


def mit_streuung(werte, nach=2, einheit=""):
    m, s = mittel(werte), streuung(werte)
    if m is None:
        return "–"
    return zahl(m, nach, einheit) + ("" if s is None else f" ± {zahl(s, nach)}")


def zelle_daten(laeufe):
    """Kennzahlen einer Zelle Auftrag × Arm aus [(ordner, meta)]."""
    z = {"n": len(laeufe), "bestanden": 0, "geprueft": 0, "schwer": [], "robust": [], "kosten": [], "dauer": [],
         "agenten": [], "gemini_schwer": [], "gemini_leicht": [], "schwer_ids": {}, "leck": 0, "fehler": 0}
    for ordner, meta in laeufe:
        z["kosten"].append(meta.get("kosten_usd"))
        z["dauer"].append(meta["dauer_s"] / 60 if meta.get("dauer_s") is not None else None)
        z["agenten"].append(meta.get("agentenlaeufe") if meta.get("agentenlaeufe") is not None else meta.get("agent_aufrufe"))
        z["leck"] += bool(meta.get("leck_verdacht"))
        z["fehler"] += bool(meta.get("fehler"))
        ab = os.path.join(ordner, "abnahme.json")
        if os.path.exists(ab):
            w = json.load(open(ab, encoding="utf-8"))["wertung"]
            z["geprueft"] += 1
            z["bestanden"] += bool(w["bestanden"])
            z["schwer"].append(w["schwer"])
            if w["robust"][1]:
                z["robust"].append(w["robust"][0] / w["robust"][1])
            for i in w["schwer_ids"]:
                z["schwer_ids"][i] = z["schwer_ids"].get(i, 0) + 1
        bl = os.path.join(ordner, "blind.json")
        if os.path.exists(bl):
            b = json.load(open(bl, encoding="utf-8"))["befunde"]
            z["gemini_schwer"].append(sum(x["schwere"] == "schwer" for x in b))
            z["gemini_leicht"].append(sum(x["schwere"] == "leicht" for x in b))
    return z


def bericht_text(laeufe):
    # V1-Arme stehen nur in VERGLEICH-V1.md, Auftrag a6 nur in VERGLEICH-V2.md
    laeufe = [(o, m) for o, m in laeufe if m["arm"] in ARME and m["auftrag"] in HAUPT_AUFTRAEGE]
    gruppen = {}
    for ordner, meta in laeufe:
        gruppen.setdefault((meta["auftrag"], meta["arm"]), []).append((ordner, meta))
    z = []
    z.append("# Großer Vergleich: Dev-Team gegen ohne Plugin und ohne Plugin mit Prüf-Prompt")
    z.append("")
    z.append(f"Erzeugt von `pilot-auswertung/vergleich.py bericht` am {jetzt_iso()[:10]}. Abnahme eingefroren: "
             f"siehe `vergleich/EINGEFROREN.md`. Aufbau und Grenzen: `vergleich/README.md`.")
    versionen = sorted({p.get("version") for _, m in laeufe for p in (m.get("plugins") or []) if p.get("name") == "dev-team"})
    if versionen:
        z.append(f"Dev-Team-Version in den Läufen: {', '.join(v for v in versionen if v)}.")
    z.append("")
    z.append("**Lesart:** *bestanden* = alle Pflichtfälle der verdeckten Abnahme. *schwer (Abnahme)* = verdeckte Fälle, "
             "deren Scheitern still falsche Ergebnisse, Datenverlust oder eine Sicherheitslücke bedeutet (Mittel je Lauf). "
             "*robust* = Anteil bestandener Randfälle. *schwer (Gemini)* = vom blinden Prüfer gemeldet, **nicht nachgestellt**. "
             "Kosten sind Listenpreise laut Messwerkzeug, Dauer ist Laufzeit, Werte als Mittel ± Standardabweichung.")
    z.append("")
    z.append("| Auftrag | Arm | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | Dauer min | Agentenläufe |")
    z.append("|---|---|---|---|---|---|---|---|---|")
    for kennung in HAUPT_AUFTRAEGE:
        for arm in ARME:
            g = gruppen.get((kennung, arm))
            if not g:
                z.append(f"| {kennung} | {ARME[arm]} | – | – | – | – | – | – | – |")
                continue
            d = zelle_daten(g)
            best = f"{d['bestanden']}/{d['n']}" + ("" if d["geprueft"] == d["n"] else f" ({d['geprueft']} geprüft)")
            gem = "–" if not d["gemini_schwer"] else f"{zahl(mittel(d['gemini_schwer']), 1)} / {zahl(mittel(d['gemini_leicht']), 1)}"
            z.append(f"| {kennung} | {ARME[arm]} | {best} | {mit_streuung(d['schwer'], 1)} | "
                     f"{mit_streuung([r * 100 for r in d['robust']], 0, ' %')} | {gem} | {mit_streuung(d['kosten'])} | "
                     f"{mit_streuung(d['dauer'], 1)} | {mit_streuung(d['agenten'], 1)} |")
    z.append("")
    z.append("## Summe je Arm (alle Aufträge)")
    z.append("")
    z.append("| Arm | Läufe | bestanden | schwere Fehler (Abnahme) gesamt | robust | schwer (Gemini) gesamt | Kosten $ gesamt | Dauer min gesamt |")
    z.append("|---|---|---|---|---|---|---|---|")
    for arm in ARME:
        g = [x for (k, a_), v in gruppen.items() if a_ == arm for x in v]
        if not g:
            z.append(f"| {ARME[arm]} | 0 | – | – | – | – | – | – |")
            continue
        d = zelle_daten(g)
        z.append(f"| {ARME[arm]} | {d['n']} | {d['bestanden']}/{d['n']} | {sum(d['schwer'])} | "
                 f"{mit_streuung([r * 100 for r in d['robust']], 0, ' %')} | "
                 f"{sum(d['gemini_schwer']) if d['gemini_schwer'] else '–'} | "
                 f"{zahl(sum(x for x in d['kosten'] if x is not None))} | {zahl(sum(x for x in d['dauer'] if x is not None), 0)} |")
    z.append("")
    z.append("## Häufigste schwere Fehler laut Abnahme")
    z.append("")
    for kennung in HAUPT_AUFTRAEGE:
        teile = []
        for arm in ARME:
            g = gruppen.get((kennung, arm))
            if g:
                ids = zelle_daten(g)["schwer_ids"]
                if ids:
                    teile.append(f"{ARME[arm]}: " + ", ".join(f"{i} ({n}×)" for i, n in sorted(ids.items(), key=lambda x: -x[1])))
        if teile:
            z.append(f"- **{kennung}** – " + "; ".join(teile))
    z.append("")
    hinweise = []
    for (kennung, arm), g in sorted(gruppen.items()):
        d = zelle_daten(g)
        if d["n"] < 3:
            hinweise.append(f"{kennung}/{arm}: nur {d['n']} Lauf/Läufe (Ziel: mindestens 3).")
        if d["leck"]:
            hinweise.append(f"{kennung}/{arm}: {d['leck']} Lauf/Läufe mit Verdacht auf Zugriff auf die Abnahme (Spur prüfen).")
        if d["fehler"]:
            hinweise.append(f"{kennung}/{arm}: {d['fehler']} Lauf/Läufe mit Fehler des Messwerkzeugs (zählen als nicht bestanden).")
    modelle = {}
    for ordner, _ in laeufe:
        bl = os.path.join(ordner, "blind.json")
        if os.path.exists(bl):
            m = json.load(open(bl, encoding="utf-8")).get("modell", "?")
            modelle[m] = modelle.get(m, 0) + 1
    if len(modelle) > 1:
        hinweise.append("Blinde Prüfung mit verschiedenen Modellen (Kontingent): "
                        + ", ".join(f"{m} {n}×" for m, n in sorted(modelle.items())) + ".")
    if hinweise:
        z.append("## Hinweise")
        z.append("")
        z += [f"- {h}" for h in hinweise]
        z.append("")
    z.append("## Was diese Messung nicht zeigt")
    z.append("")
    z.append("- Gemini-Befunde sind gemeldet, nicht nachgestellt. Belastbar sind die Spalten der verdeckten Abnahme.")
    z.append("- Blindheit nur teilweise: Ablauf-Unterlagen (`docs/`, `.dev-team/`, Entwurf) sind entfernt, Menge und Art der Tests verraten den Arm aber oft.")
    z.append("- Kleine Aufträge in einer Messumgebung ohne Netz, mit schreibgeschütztem `.git`: Zweige, Pull Requests und Übergaben des Dev-Teams laufen hier nicht.")
    z.append("- Kosten sind Listenpreise; Wartezeit durch Nutzungslimits ist nicht eingerechnet.")
    z.append("- Grenze je Lauf: 200 Züge und 60 Minuten (Höchstwerte des Messwerkzeugs, für alle Arme gleich). Ein Lauf, "
             "der sie reißt, zählt als nicht bestanden, wenn sein Ergebnis die Pflichtfälle nicht schafft – das trifft vor "
             "allem das Dev-Team, das im Pilot bis 89 Minuten brauchte.")
    z.append("")
    return "\n".join(z)


def dev_team_version(g):
    vs = sorted({p.get("version") or "?" for _, m in g for p in (m.get("plugins") or []) if p.get("name") == "dev-team"})
    return ", ".join(vs) or "–"


def an_grenze(g):
    return sum(1 for _, m in g if (m.get("dauer_s") or 0) >= GRENZEN["timeout_seconds"]
               or (m.get("zuege") or 0) >= GRENZEN["max_turns"])


def rollen_text(g):
    rollen = {}
    for _, m in g:
        for r, n in (m.get("rollen") or {}).items():
            rollen[r] = rollen.get(r, 0) + n
    return ", ".join(f"{r} {n}" for r, n in sorted(rollen.items(), key=lambda x: (-x[1], x[0]))) or "–"


def zusatz_zeile(name, g, d):
    """Eine Tabellenzeile der Zusatzmessungen V1/V2 (Arm, Version, Läufe, Abnahme, Kosten, Rollen)."""
    best = f"{d['bestanden']}/{d['n']}" + ("" if d["geprueft"] == d["n"] else f" ({d['geprueft']} geprüft)")
    gem = "–" if not d["gemini_schwer"] else f"{zahl(mittel(d['gemini_schwer']), 1)} / {zahl(mittel(d['gemini_leicht']), 1)}"
    return (f"| {name} | {dev_team_version(g)} | {d['n']} | {best} | {mit_streuung(d['schwer'], 1)} | "
            f"{mit_streuung([r * 100 for r in d['robust']], 0, ' %')} | {gem} | {mit_streuung(d['kosten'])} | "
            f"{mit_streuung(d['dauer'], 1)} | {mit_streuung([m.get('zuege') for _, m in g], 0)} | "
            f"{mit_streuung(d['agenten'], 1)} | {an_grenze(g)} | {rollen_text(g)} |")


def vorzeichen(x, nach):
    return ("+" if x >= 0 else "−") + zahl(abs(x), nach)


def unterschied(b, k, name_k, name_b):
    """Zeile „k − b“ (Mittel je Lauf) für zwei Zellen aus zelle_daten."""
    def diff(feld, faktor=1, nach=2):
        mb, mk = mittel(b[feld]), mittel(k[feld])
        return "–" if mb is None or mk is None else vorzeichen((mk - mb) * faktor, nach)
    anteil = lambda d: d["bestanden"] / d["n"] if d["n"] else 0
    return (f"**{name_k} − {name_b} (Mittel je Lauf):** "
            f"bestanden {vorzeichen((anteil(k) - anteil(b)) * 100, 0)} Prozentpunkte · schwere Fehler {diff('schwer', nach=1)} · "
            f"robust {diff('robust', 100, 0)} Prozentpunkte · Kosten {diff('kosten')} $ · Dauer {diff('dauer', nach=1)} min · "
            f"Agentenläufe {diff('agenten', nach=1)}")


def bericht_v1_text(laeufe):
    """VERGLEICH-V1.md: a2, Arme bedarf und kunde getrennt; der Dev-Team-Arm des Hauptvergleichs nur zum Vergleich."""
    gruppen = {}
    for ordner, meta in laeufe:
        if meta["auftrag"] in V1_AUFTRAEGE and meta["arm"] in (*ARME_V1, "devteam"):
            gruppen.setdefault((meta["auftrag"], meta["arm"]), []).append((ordner, meta))
    version = dev_team_version
    z = ["# V1: Besetzung `kunde` gegen Standard `bedarf` (kleine App a2)", "",
         f"Erzeugt von `pilot-auswertung/vergleich.py bericht --v1` am {jetzt_iso()[:10]}. Frage aus "
         "`docs/VERSCHLANKEN.md` (V1): Lohnt sich die Besetzung `kunde` (Architekt, Kritiker, verdeckte Abnahmetests, "
         "Prüfung je Meilenstein, Übergabe) gegenüber dem Standard `bedarf`/Leicht? Davon hängen bis zu 6 Rollen ab. "
         "Gleicher Auftragstext, Ausgangsstand und Grenzen (200 Züge, 60 min) wie im Hauptvergleich, unveränderte "
         "eingefrorene Abnahme (`vergleich/EINGEFROREN.md`, Nachtrag V1). Einziger Unterschied der Arme: das Kurzwort "
         "`kunde` im Aufruf.", "",
         "**Lesart:** wie `VERGLEICH.md`. *Zeitgrenze* = Läufe, die 60 Minuten oder 200 Züge erreicht haben. "
         "*Rollen* = Agentenstarts nach Rolle über alle Läufe des Arms.", "",
         "## V1", "",
         "| Arm | Dev-Team | Läufe | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | "
         "Dauer min | Züge | Agentenläufe | Zeitgrenze | Rollen |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    daten = {}
    for kennung in V1_AUFTRAEGE:
        for arm in (*ARME_V1, "devteam"):
            g = gruppen.get((kennung, arm))
            name = ALLE_ARME[arm] + (" (Hauptvergleich, nur zum Vergleich)" if arm == "devteam" else "")
            if not g:
                if arm != "devteam":
                    z.append(f"| {name} | – | 0 | – | – | – | – | – | – | – | – | – | – |")
                continue
            daten[arm] = zelle_daten(g)
            z.append(zusatz_zeile(name, g, daten[arm]))
    z.append("")
    if "bedarf" in daten and "kunde" in daten:
        z += [unterschied(daten["bedarf"], daten["kunde"], "kunde", "bedarf"), "",
              "Entscheidungsregel (vorher festgelegt): `kunde` lohnt sich nur, wenn er weniger schwere Fehler oder mehr "
              "bestandene Läufe bringt als `bedarf`. Sonst sind die Rollen, die nur `kunde` holt, Kandidaten zum Streichen "
              "– mit Simons Ja und nach `docs/VERSCHLANKEN.md`.", ""]
    z += ["## Schwere Fehler laut Abnahme", ""]
    for arm in (*ARME_V1, "devteam"):
        if arm in daten and daten[arm]["schwer_ids"]:
            z.append(f"- {ALLE_ARME[arm]}: " + ", ".join(
                f"{i} ({n}×)" for i, n in sorted(daten[arm]["schwer_ids"].items(), key=lambda x: -x[1])))
    if not any(daten[a_]["schwer_ids"] for a_ in daten):
        z.append("- keine")
    z.append("")
    hinweise = []
    for arm in ARME_V1:
        d = daten.get(arm)
        if not d:
            continue
        if d["n"] < V1_LAEUFE:
            hinweise.append(f"{arm}: nur {d['n']} Lauf/Läufe (Ziel: {V1_LAEUFE}).")
        if d["geprueft"] < d["n"]:
            hinweise.append(f"{arm}: {d['n'] - d['geprueft']} Lauf/Läufe noch ohne Abnahme (`abnahme --arme bedarf,kunde`).")
        if d["leck"]:
            hinweise.append(f"{arm}: {d['leck']} Lauf/Läufe mit Verdacht auf Zugriff auf die Abnahme (Spur prüfen).")
        if d["fehler"]:
            hinweise.append(f"{arm}: {d['fehler']} Lauf/Läufe mit Fehler des Messwerkzeugs (zählen als nicht bestanden).")
    vs = {arm: version(gruppen[(k_, arm)]) for (k_, arm) in gruppen if arm in ARME_V1}
    if len(set(vs.values())) > 1:
        hinweise.append("Arme mit verschiedenen Dev-Team-Versionen: " + ", ".join(f"{a_} {v_}" for a_, v_ in sorted(vs.items())) + ".")
    if hinweise:
        z += ["## Hinweise", ""] + [f"- {h}" for h in hinweise] + [""]
    z += ["## Was diese Messung nicht zeigt", "",
          "- Ein Auftrag (kleine App ohne Anmeldung). Bei Aufträgen mit Kundendaten oder Anmeldung gelten Untergrenzen "
          "(`sicherheitspruefer`, verdeckte Tests) unabhängig von der Besetzung.",
          "- Die Messumgebung hat kein Netz und ein schreibgeschütztes `.git`: Übergabe, Pull Request und Vorschau, die "
          "`kunde` zusätzlich verlangt, laufen hier nicht. Der Nutzen der Übergabe-Unterlagen ist nicht gemessen.",
          "- Ein Durchgang ohne Rückfragen; ein Arm, der nach dem Entwurf stehen bleibt, zählt so, wie er im Ordner liegt.",
          "- Der Dev-Team-Arm des Hauptvergleichs lief mit einer älteren Version; er steht nur zur Einordnung da.",
          "- Kosten sind Listenpreise laut Messwerkzeug.", ""]
    return "\n".join(z)


def regel_v2(b, k):
    """Die vorher festgelegte Entscheidungsregel: kunde lohnt sich nur bei weniger schweren Fehlern oder mehr
    bestandenen Läufen als bedarf. Liefert (Urteil, Begründung); None, solange nicht alle Läufe geprüft sind."""
    fertig = lambda d: d and d["n"] >= V2_LAEUFE and d["geprueft"] == d["n"]
    if not (fertig(b) and fertig(k)):
        return None, f"noch offen: je Arm {V2_LAEUFE} Läufe mit Abnahme nötig"
    sb, sk = mittel(b["schwer"]) or 0, mittel(k["schwer"]) or 0
    besser = []
    if k["bestanden"] > b["bestanden"]:
        besser.append(f"mehr bestandene Läufe ({k['bestanden']} gegen {b['bestanden']})")
    if sk < sb:
        besser.append(f"weniger schwere Fehler je Lauf ({zahl(sk, 1)} gegen {zahl(sb, 1)})")
    schlechter = []
    if k["bestanden"] < b["bestanden"]:
        schlechter.append("weniger bestandene Läufe")
    if sk > sb:
        schlechter.append("mehr schwere Fehler")
    if besser:
        return True, "kunde bringt " + " und ".join(besser) + (f" (aber {', '.join(schlechter)})" if schlechter else "")
    return False, ("kunde bringt weder weniger schwere Fehler noch mehr bestandene Läufe"
                   + (f" ({', '.join(schlechter)})" if schlechter else ""))


def bericht_v2_text(laeufe):
    """VERGLEICH-V2.md: a6, Arme bedarf, kunde und ohne; Rollen je Arm; Entscheidungsregel."""
    gruppen = {}
    for ordner, meta in laeufe:
        if meta["auftrag"] in V2_AUFTRAEGE and meta["arm"] in V2_ARME:
            gruppen.setdefault(meta["arm"], []).append((ordner, meta))
    z = ["# V2: Besetzung `kunde` gegen Standard `bedarf` (mittelgroße App a6 mit Anmeldung)", "",
         f"Erzeugt von `pilot-auswertung/vergleich.py bericht --v2` am {jetzt_iso()[:10]}. V1 (`VERGLEICH-V1.md`) zeigte "
         "bei der kleinen App a2 keinen Nutzen von `kunde` (+57 % Kosten); Architekt, Kritiker, Designer und Entwickler "
         "liefen nie. V2 stellt dieselbe Frage an einem mittelgroßen Auftrag mit Anmeldung, Rollen und Datenmodell: "
         "a6 Vereinsverwaltung (`vergleich/auftraege/a6-verein/auftrag.md`). Eigene verdeckte Abnahme, eingefroren vor dem "
         "ersten Lauf (`vergleich/EINGEFROREN.md`, Nachtrag V2). Gleicher Auftragstext und gleiche Grenzen (200 Züge, "
         "60 min) für alle Arme; `bedarf` und `kunde` unterscheiden sich nur im Kurzwort `kunde` im Aufruf, `ohne` läuft "
         "ohne Plugin (zur Einordnung).", "",
         "**Lesart:** *bestanden* = alle Pflichtfälle der verdeckten Abnahme. *schwer* = verdeckte Fälle, deren Scheitern "
         "eine Sicherheitslücke, Datenverlust oder still falsche Ergebnisse bedeutet (Mittel je Lauf). *robust* = Anteil "
         "bestandener Randfälle. *Zeitgrenze* = Läufe, die 60 Minuten oder 200 Züge erreicht haben. *Rollen* = "
         "Agentenstarts nach Rolle über alle Läufe des Arms. Werte als Mittel ± Standardabweichung.", "",
         "## V2", "",
         "| Arm | Dev-Team | Läufe | bestanden | schwer (Abnahme) | robust | schwer / leicht (Gemini) | Kosten $ | "
         "Dauer min | Züge | Agentenläufe | Zeitgrenze | Rollen |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    namen = {"bedarf": ALLE_ARME["bedarf"], "kunde": ALLE_ARME["kunde"], "ohne": "ohne Plugin (Einordnung)"}
    daten = {}
    for arm in V2_ARME:
        g = gruppen.get(arm)
        if not g:
            z.append(f"| {namen[arm]} | – | 0 | – | – | – | – | – | – | – | – | – | – |")
            continue
        daten[arm] = zelle_daten(g)
        z.append(zusatz_zeile(namen[arm], g, daten[arm]))
    z.append("")
    if "bedarf" in daten and "kunde" in daten:
        z += [unterschied(daten["bedarf"], daten["kunde"], "kunde", "bedarf"), ""]
    if "bedarf" in daten and "ohne" in daten:
        z += [unterschied(daten["ohne"], daten["bedarf"], "bedarf", "ohne"), ""]
    z += ["## Entscheidungsregel (vorher festgelegt)", "",
          "`kunde` lohnt sich nur, wenn er **weniger schwere Fehler oder mehr bestandene Läufe** bringt als `bedarf`. "
          "Sonst sind die Rollen, die nur `kunde` holt, Kandidaten zum Streichen – mit Simons Ja und nach "
          "`docs/VERSCHLANKEN.md`. Kosten und Dauer entscheiden nicht, sie stehen nur daneben.", ""]
    urteil, grund = regel_v2(daten.get("bedarf"), daten.get("kunde"))
    z.append("**Ergebnis nach der Regel:** " + {True: "`kunde` lohnt sich – ", False: "`kunde` lohnt sich nicht – ",
                                                None: ""}[urteil] + grund + ".")
    nur_kunde = sorted({r for _, m in gruppen.get("kunde", []) for r in (m.get("rollen") or {})}
                       - {r for _, m in gruppen.get("bedarf", []) for r in (m.get("rollen") or {})})
    z += ["", "Rollen, die nur in `kunde` gestartet wurden: " + (", ".join(f"`{r}`" for r in nur_kunde) or "keine") + ".", ""]
    z += ["## Schwere Fehler und verfehlte Pflichtfälle laut Abnahme", ""]
    leer = True
    for arm in V2_ARME:
        if arm not in daten:
            continue
        pflicht = {}
        for ordner, _ in gruppen[arm]:
            ab = os.path.join(ordner, "abnahme.json")
            if os.path.exists(ab):
                for f in json.load(open(ab, encoding="utf-8"))["faelle"]:
                    if f["art"] == "pflicht" and f["ok"] is not True:
                        pflicht[f["id"]] = pflicht.get(f["id"], 0) + 1
        teile = []
        if daten[arm]["schwer_ids"]:
            teile.append("schwer: " + ", ".join(f"{i} ({n}×)" for i, n in sorted(daten[arm]["schwer_ids"].items(), key=lambda x: -x[1])))
        if pflicht:
            teile.append("Pflicht verfehlt: " + ", ".join(f"{i} ({n}×)" for i, n in sorted(pflicht.items(), key=lambda x: -x[1])))
        if teile:
            leer = False
            z.append(f"- {namen[arm]}: " + "; ".join(teile))
    if leer:
        z.append("- keine")
    z.append("")
    hinweise = []
    for arm in V2_ARME:
        d = daten.get(arm)
        if not d:
            hinweise.append(f"{arm}: noch keine Läufe.")
            continue
        if d["n"] < V2_LAEUFE:
            hinweise.append(f"{arm}: nur {d['n']} Lauf/Läufe (Ziel: {V2_LAEUFE}).")
        if d["geprueft"] < d["n"]:
            hinweise.append(f"{arm}: {d['n'] - d['geprueft']} Lauf/Läufe noch ohne Abnahme (`abnahme --auftraege a6`).")
        if d["leck"]:
            hinweise.append(f"{arm}: {d['leck']} Lauf/Läufe mit Verdacht auf Zugriff auf die Abnahme (Spur prüfen).")
        if d["fehler"]:
            hinweise.append(f"{arm}: {d['fehler']} Lauf/Läufe mit Fehler des Messwerkzeugs (zählen als nicht bestanden).")
    vs = {arm: dev_team_version(gruppen[arm]) for arm in ("bedarf", "kunde") if arm in gruppen}
    if len(set(vs.values())) > 1:
        hinweise.append("Arme mit verschiedenen Dev-Team-Versionen: " + ", ".join(f"{a_} {v_}" for a_, v_ in sorted(vs.items())) + ".")
    if hinweise:
        z += ["## Hinweise", ""] + [f"- {h}" for h in hinweise] + [""]
    z += ["## Was diese Messung nicht zeigt", "",
          f"- Ein Auftrag, {V2_LAEUFE} Läufe je Arm: kleine Unterschiede (ein Lauf mehr oder weniger) sind Zufall möglich; "
          "die Regel wertet sie trotzdem so, wie sie vorher festgelegt wurde.",
          "- Die Oberfläche wird nur bei Anmeldung, Mitgliederliste und Skript in Namen geprüft (Browser); Bedienbarkeit "
          "und Aussehen der übrigen Bildschirme nicht.",
          "- Die Messumgebung hat kein Netz und ein schreibgeschütztes `.git`: Übergabe, Pull Request und Vorschau, die "
          "`kunde` zusätzlich verlangt, laufen hier nicht. Der Nutzen der Übergabe-Unterlagen ist nicht gemessen.",
          "- Ein Durchgang ohne Rückfragen; ein Arm, der nach dem Entwurf stehen bleibt, zählt so, wie er im Ordner liegt.",
          "- Kosten sind Listenpreise laut Messwerkzeug.", ""]
    return "\n".join(z)


def cmd_bericht(a):
    verlange_eingefroren()
    if a.v2:
        ausgabe = a.ausgabe if a.ausgabe != BERICHT else BERICHT_V2
        with open(ausgabe, "w", encoding="utf-8") as f:
            f.write(bericht_v2_text(alle_laeufe()))
        print(f"geschrieben: {os.path.relpath(ausgabe, REPO)}")
        return
    if a.v1:
        ausgabe = a.ausgabe if a.ausgabe != BERICHT else BERICHT_V1
        with open(ausgabe, "w", encoding="utf-8") as f:
            f.write(bericht_v1_text(alle_laeufe()))
        print(f"geschrieben: {os.path.relpath(ausgabe, REPO)}")
        return
    text = bericht_text(alle_laeufe())
    with open(a.ausgabe, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"geschrieben: {os.path.relpath(a.ausgabe, REPO)}")


# ---------------------------------------------------------------- Aufruf

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="befehl", required=True)
    s = sub.add_parser("einfrieren")
    s.add_argument("--neu", action="store_true", help="nur für Tests: vorhandene Liste ersetzen")
    s.set_defaults(fn=cmd_einfrieren)
    sub.add_parser("pruefsummen").set_defaults(fn=cmd_pruefsummen)
    s = sub.add_parser("v1-eintragen", help="Nachtrag V1 mit Prüfsummen in EINGEFROREN.md (einmal, vor dem ersten V1-Lauf)")
    s.add_argument("--datum")
    s.set_defaults(fn=cmd_v1_eintragen)
    s = sub.add_parser("v2-eintragen", help="Nachtrag V2 mit Prüfsummen in EINGEFROREN.md (einmal, vor dem ersten V2-Lauf)")
    s.add_argument("--datum")
    s.set_defaults(fn=cmd_v2_eintragen)
    s = sub.add_parser("vorbereiten")
    s.add_argument("--ziel", required=True)
    s.add_argument("--v1", action="store_true", help="nur das Dev-Team-Mess-Plugin mit vg-a2-bedarf und vg-a2-kunde")
    s.add_argument("--v2", action="store_true", help="dev-team mit vg-a6-bedarf/-kunde und vergleich-leer mit vg-a6-ohne")
    s.add_argument("--stand", help="Dev-Team aus diesem Git-Stand (z. B. origin/main) statt aus dem Arbeitsordner")
    s.set_defaults(fn=cmd_vorbereiten)
    s = sub.add_parser("befehle")
    s.add_argument("--ziel", required=True)
    s.add_argument("--gleichzeitig", type=int, default=3)
    s.add_argument("--v1", action="store_true")
    s.add_argument("--v2", action="store_true")
    s.set_defaults(fn=cmd_befehle)
    s = sub.add_parser("sammeln")
    s.add_argument("json", nargs="+")
    s.set_defaults(fn=cmd_sammeln)
    s = sub.add_parser("abnahme")
    s.add_argument("--neu", action="store_true", help="auch schon geprüfte Läufe neu prüfen")
    s.add_argument("--arme", help="nur diese Arme, z. B. bedarf,kunde")
    s.add_argument("--auftraege", help="nur diese Aufträge, z. B. a6")
    s.set_defaults(fn=cmd_abnahme)
    s = sub.add_parser("blind")
    s.add_argument("--modell", help="erstes Gemini-Modell der Reihe")
    s.add_argument("--neu", action="store_true")
    s.add_argument("--fest", action="store_true", help="nur das erste Modell, kein Ausweichen (gleicher Prüfer für alle)")
    s.add_argument("--nur-material", action="store_true", help="nur das Material für den Prüfer schreiben, kein Netz")
    s.set_defaults(fn=cmd_blind)
    s = sub.add_parser("bericht")
    s.add_argument("--ausgabe", default=BERICHT)
    s.add_argument("--v1", action="store_true", help="nur die Zusatzmessung V1 nach VERGLEICH-V1.md")
    s.add_argument("--v2", action="store_true", help="nur die Zusatzmessung V2 nach VERGLEICH-V2.md")
    s.set_defaults(fn=cmd_bericht)
    a = ap.parse_args(argv)
    try:
        a.fn(a)
    except Fehler as e:
        print(f"Fehler: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
