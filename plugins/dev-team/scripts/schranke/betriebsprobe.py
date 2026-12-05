"""Test-Schranke: Betriebsprobe für Betriebs-Apps (docs/uebergabe/BETRIEBSPROBE.md).

Eine Betriebs-App wird von anderen installiert und betrieben. Bevor sie als fertig gilt, hat jemand sie in einer frischen
Kopie nur nach docs/uebergabe/ installiert, Beispieldaten angelegt, gesichert, gelöscht, wiederhergestellt und (falls es
eine Vorversion gibt) von ihr aus aktualisiert. Ablauf: skills/uebergabe/betriebsprobe.md.

Betriebs-App heißt: "betrieb": true in .claude/dev-team.json, oder der Schlüssel fehlt und docs/uebergabe/installation.md
existiert. "betrieb": false (Werkzeug für den Eigengebrauch) nimmt das Projekt aus – das ist eine Lockerung und braucht
Simons Freigabe (teamkonfig.NUR_STRENGER).

Die Schranke blockiert nur mit --auslieferung (Ende von Phase B, vor dem Merge nach main); am Meilenstein warnt sie.
ziel_pruefen.py verlangt die Probe immer am Auftragsende.

Gültig ist eine Probe nur, wenn die Datei Probe-Datum und Stand (Commit) nennt, der Stand im Verlauf von HEAD liegt, seit
dem Stand kein Code geändert wurde (nur Doku/Tests), das Probe-Datum nicht älter ist als der letzte Code-Commit und jeder
Schritt ✅ ist (Update darf nur „entfällt“ sein, wenn es noch keinen Versions-Tag gibt).
"""

import os
import re
import subprocess
from datetime import datetime

DATEI = "docs/uebergabe/BETRIEBSPROBE.md"
ANLEITUNG = "docs/uebergabe/installation.md"
ABLAUF = "skills/uebergabe/betriebsprobe.md"

# Schritt -> Erkennung in der ersten Tabellenspalte
SCHRITTE = (
    ("Installation", r"install"),
    ("Beispieldaten anlegen", r"beispiel|daten\s+anlegen"),
    ("Sichern", r"sicher|backup"),
    ("Löschen", r"l(ö|oe)sch"),
    ("Wiederherstellen", r"wiederher|restore"),
    ("Update von Vorversion", r"update|aktualisier"),
)

# Was keine Code-Änderung ist: Doku, Tests, Team-Dateien
OHNE_CODE = [":(exclude)docs", ":(exclude)tests", ":(exclude)test", ":(exclude)e2e", ":(exclude).claude",
             ":(exclude).dev-team", ":(exclude,glob)**/*.md"]


def _git(wurzel, *args):
    try:
        r = subprocess.run(["git", *args], cwd=wurzel, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=20)
        return r.returncode, r.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def ist_betriebs_app(wurzel, konfig):
    """-> (True/False, Grund)."""
    wert = (konfig or {}).get("betrieb")
    if wert is True:
        return True, '"betrieb": true in .claude/dev-team.json'
    if wert is False:
        return False, "Werkzeug für den Eigengebrauch (\"betrieb\": false)"
    if os.path.isfile(os.path.join(wurzel, ANLEITUNG)):
        return True, "%s vorhanden (wird von anderen installiert)" % ANLEITUNG
    return False, "keine Betriebs-App"


def _zeitpunkt(text):
    m = re.search(r"^\s*\**Probe-Datum:?\**:?\s*(\d{4}-\d{2}-\d{2})(?:[ T](\d{1,2}:\d{2}))?", text, re.M | re.I)
    if not m:
        return None
    try:
        return datetime.strptime("%s %s" % (m.group(1), m.group(2) or "23:59"), "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def _zeilen(text):
    """Tabellenzeilen -> {Schritt: Ergebnis-Zelle}."""
    gefunden = {}
    for zeile in text.splitlines():
        if not zeile.strip().startswith("|"):
            continue
        zellen = [z.strip() for z in zeile.strip().strip("|").split("|")]
        if len(zellen) < 2 or set(zellen[0]) <= set("-: "):
            continue
        for name, muster in SCHRITTE:
            if name not in gefunden and re.search(muster, zellen[0], re.I):
                gefunden[name] = zellen[1]
                break
    return gefunden


def probe_fehler(wurzel):
    """-> Liste der Gründe, warum die Probe nicht gilt (leer = gültig)."""
    pfad = os.path.join(wurzel, DATEI)
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return ["%s fehlt" % DATEI]
    fehler = []
    zeit = _zeitpunkt(text)
    if zeit is None:
        fehler.append("kein Probe-Datum (Zeile „Probe-Datum: JJJJ-MM-TT HH:MM“)")
    m = re.search(r"^\s*\**Stand:?\**:?\s*`?([0-9a-f]{7,40})`?", text, re.M | re.I)
    stand = None
    if not m:
        fehler.append("kein Stand (Zeile „Stand: <Commit>“ – der geprüfte Commit)")
    else:
        code, stand = _git(wurzel, "rev-parse", "--verify", "-q", m.group(1) + "^{commit}")
        if code != 0 or not stand:
            fehler.append("Stand %s ist kein bekannter Commit" % m.group(1))
            stand = None
        elif _git(wurzel, "merge-base", "--is-ancestor", stand, "HEAD")[0] != 0:
            fehler.append("Stand %s liegt nicht im Verlauf des aktuellen Stands" % m.group(1))
            stand = None
    if stand:
        _, geaendert = _git(wurzel, "diff", "--name-only", stand, "HEAD", "--", ".", *OHNE_CODE)
        if geaendert:
            dateien = geaendert.splitlines()
            fehler.append("Code seit der Probe geändert (%s%s) – Probe wiederholen"
                          % (", ".join(dateien[:3]), " …" if len(dateien) > 3 else ""))
    if zeit is not None:
        _, letzte = _git(wurzel, "log", "-1", "--format=%cI", "HEAD", "--", ".", *OHNE_CODE)
        if letzte:
            try:
                commit_zeit = datetime.fromisoformat(letzte).astimezone().replace(tzinfo=None, second=0, microsecond=0)
                if zeit < commit_zeit:
                    fehler.append("Probe-Datum %s ist älter als der letzte Code-Commit (%s)"
                                  % (zeit.strftime("%Y-%m-%d %H:%M"), commit_zeit.strftime("%Y-%m-%d %H:%M")))
            except ValueError:
                pass
    ergebnisse = _zeilen(text)
    _, tags = _git(wurzel, "tag", "--merged", "HEAD")
    for name, _muster in SCHRITTE:
        zelle = ergebnisse.get(name)
        if zelle is None:
            fehler.append("Schritt „%s“ fehlt in der Tabelle" % name)
        elif "❌" in zelle or "🔴" in zelle:
            fehler.append("Schritt „%s“ ist rot" % name)
        elif "✅" in zelle or "🟢" in zelle:
            continue
        elif re.search(r"entf(ä|ae)llt", zelle, re.I) and name == "Update von Vorversion":
            if tags.strip():
                fehler.append("Update „entfällt“, aber es gibt eine Vorversion (Tag %s) – Update ausprobieren"
                              % tags.splitlines()[-1])
        else:
            fehler.append("Schritt „%s“ ohne Ergebnis ✅/❌ (%s)" % (name, zelle[:40] or "leer"))
    return fehler


def betriebsprobe_pruefen(e, wurzel, konfig, fg, auslieferung=False):
    """In der Schranke --rolle projektleiter. Rot nur bei --auslieferung (Ende von Phase B, vor dem Merge nach main),
    sonst eine Warnung – eine Probe je Meilenstein kostet einen Tester-Lauf ohne mehr Sicherheit. Ohne
    Installationsanleitung und mit dem Freigabe-Stichwort „betriebsprobe“ ebenfalls nur eine Warnung."""
    betrieb, grund = ist_betriebs_app(wurzel, konfig)
    if not betrieb:
        return
    fehler = probe_fehler(wurzel)
    if not fehler:
        e.o("Betriebsprobe gültig (%s)." % DATEI)
        return
    text = ("Betriebs-App (%s) ohne gültige Betriebsprobe: %s. Ablauf: ${CLAUDE_PLUGIN_ROOT}/%s"
            % (grund, "; ".join(fehler), ABLAUF))
    if not auslieferung:
        e.w(text + " (Meilenstein: nur Hinweis – Pflicht vor der Auslieferung, Schranke mit --auslieferung)")
        return
    if not os.path.isfile(os.path.join(wurzel, ANLEITUNG)):
        e.w(text + " (noch keine Installationsanleitung – spätestens vor der Übergabe nötig)")
        return
    (e.w if fg.deckt("betriebsprobe") else e.f)(text + fg.text("betriebsprobe"))
