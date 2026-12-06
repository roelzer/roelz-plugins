"""Schwere Befunde blockieren den Abschluss (seit 3.64): offener 🔴-Bericht des Reviewers sperrt den Merge nach main.

Anlass: Großer Vergleich, Nachmessung a3 – im Weg Leicht laufen nur Projektleiter und ein `reviewer`. Bis 3.63 prüfte
die Schranke nur, OB der Reviewer gelaufen ist, nicht sein Urteil; die Merge-Sperre prüfte nur den GitHub-Lauf. Ein
belegter 🔴 (still falsches Ergebnis, Datenverlust, Sicherheitslücke, Rechtspflicht) hielt den Merge also nicht auf.

Gelesen werden die Berichte, die der Agenten-Log-Hook schreibt: docs/pruefberichte/JJJJMMTT-HHMMSS-reviewer-<id>.md.
Urteil = letzte Zeile mit „Urteil“ und genau einem Ampelzeichen (sonst Wort rot/gelb/grün nach „Urteil“/„Ampel“),
ersatzweise das einzige Ampelzeichen der ersten drei Zeilen des Berichts.

Ein 🔴-Bericht gilt als erledigt, wenn
  1. ein späterer Reviewer-Bericht (Modus nachpruefung) mit Urteil 🟢/🟡 seinen Dateinamen nennt, oder
  2. eine Zeile in docs/BEFUNDE_ERLEDIGT.md seinen Dateinamen und einen Commit nennt, der nach dem Bericht entstand,
     im geprüften Stand enthalten ist und eine Testdatei ändert (Behebung mit Test, Weg Leicht ohne zweiten Prüflauf),
     oder
  3. eine Freigabe in .claude/freigaben.md mit Stichwort `befund` den Dateinamen in der Geltung und Simons Antwort
     im Grund nennt (Simon entscheidet, dass der Befund bleiben darf).
Ehrlich: Zeile 2 schreibt der Projektleiter selbst. Sie beweist nicht, dass der Fehler weg ist, aber sie erzwingt
einen Commit mit Test nach dem Befund – vorher ging es auch ganz ohne.
"""

import os
import re
import subprocess
from datetime import datetime

URTEIL_AMPEL = ("🔴", "🟡", "🟢")
URTEIL_WORT = {"rot": "🔴", "gelb": "🟡", "grün": "🟢", "gruen": "🟢"}
REVIEWER_BERICHT = re.compile(r"^(\d{8}-\d{6})-reviewer-[A-Za-z0-9_-]+\.md$")
ERLEDIGT_DATEI = os.path.join("docs", "BEFUNDE_ERLEDIGT.md")
COMMIT_MUSTER = re.compile(r"\b[0-9a-f]{7,40}\b")
TESTPFAD = re.compile(r"(^|/)(tests?|spec|specs|__tests__|e2e)/|(^|/)test_[^/]+$|_test\.[A-Za-z0-9]+$"
                      r"|\.(test|spec)\.[A-Za-z0-9]+$", re.IGNORECASE)


def _git_befund(ordner, *args):
    try:
        r = subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=15,
                           encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def _lies_bericht(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def _ein_zeichen(zeile):
    gefunden = {a for a in URTEIL_AMPEL if a in zeile}
    return gefunden.pop() if len(gefunden) == 1 else None


def urteil(text):
    """Ampel des Berichts (🔴/🟡/🟢) oder None, wenn kein eindeutiges Urteil erkennbar ist."""
    zeilen = text.splitlines()
    for z in reversed(zeilen):
        if re.search(r"urteil", z, re.IGNORECASE):
            a = _ein_zeichen(z)
            if a:
                return a
            w = re.search(r"(urteil|ampel)\W{0,6}(rot|gelb|grün|gruen)\b", z, re.IGNORECASE)
            if w:
                return URTEIL_WORT[w.group(2).lower()]
    anfang = [z for z in zeilen if z.strip() and not z.startswith("# Bericht ")][:3]
    for z in anfang:
        a = _ein_zeichen(z)
        if a:
            return a
        w = re.search(r"(urteil|ampel)\W{0,6}(rot|gelb|grün|gruen)\b", z, re.IGNORECASE)
        if w:
            return URTEIL_WORT[w.group(2).lower()]
    return None


def _bericht_zeit(name):
    try:
        return datetime.strptime(name[:15], "%Y%m%d-%H%M%S").timestamp()
    except ValueError:
        return 0.0


def reviewer_berichte(hauptordner, seit_ts=None):
    """[(dateiname, text)] der Reviewer-Berichte seit dem Zeitpunkt, zeitlich sortiert."""
    ordner = os.path.join(hauptordner, "docs", "pruefberichte")
    try:
        namen = sorted(os.listdir(ordner))
    except OSError:
        return []
    grenze = datetime.fromtimestamp(seit_ts).strftime("%Y%m%d-%H%M%S") if seit_ts is not None else ""
    return [(n, _lies_bericht(os.path.join(ordner, n))) for n in namen if REVIEWER_BERICHT.match(n) and n[:15] >= grenze]


def _auftraggeber_muster():
    """Simon oder der eingestellte Auftraggeber (scripts/auftraggeber.py); ohne Einstellung nur Simon."""
    try:
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import auftraggeber
        return auftraggeber.namen_muster()
    except ImportError:
        return "Simon"


def _simon_freigabe(hauptordner, name):
    for z in _lies_bericht(os.path.join(hauptordner, ".claude", "freigaben.md")).splitlines():
        teile = [t.strip() for t in z.strip().strip("|").split("|")]
        if (len(teile) >= 4 and teile[1].lower() == "befund" and name in teile[2]
                and re.search(r"\b%s\b" % _auftraggeber_muster(), " ".join(teile[3:]))):
            return True
    return False


def _erledigt_zeile(ordner_liste, wurzel, name, kopf):
    """None = belegt erledigt. Sonst Grund, warum die Zeile nicht reicht (oder dass sie fehlt)."""
    zeilen = []
    for o in ordner_liste:
        zeilen += [z for z in _lies_bericht(os.path.join(o, ERLEDIGT_DATEI)).splitlines() if name in z]
    if not zeilen:
        return "keine Zeile in docs/BEFUNDE_ERLEDIGT.md"
    gruende = []
    for z in zeilen:
        for kurz in COMMIT_MUSTER.findall(z.replace(name, "")):
            sha = _git_befund(wurzel, "rev-parse", "--verify", "-q", kurz + "^{commit}")
            if not sha:
                gruende.append("Commit %s unbekannt" % kurz)
                continue
            if kopf and _git_befund(wurzel, "merge-base", "--is-ancestor", sha, kopf) is None:
                gruende.append("Commit %s ist nicht im geprüften Stand" % kurz)
                continue
            zeit = _git_befund(wurzel, "log", "-1", "--format=%ct", sha)
            if not zeit or int(zeit) + 60 < _bericht_zeit(name):
                gruende.append("Commit %s ist älter als der Bericht" % kurz)
                continue
            dateien = (_git_befund(wurzel, "show", "--name-only", "--format=", sha) or "").splitlines()
            if not any(TESTPFAD.search(d) for d in dateien):
                gruende.append("Commit %s ändert keine Testdatei" % kurz)
                continue
            return None
    return "; ".join(gruende) or "Zeile in docs/BEFUNDE_ERLEDIGT.md ohne Commit"


def offene_rote(hauptordner, wurzel, seit_ts=None, kopf="HEAD"):
    """[(dateiname, grund)] der Reviewer-Berichte mit Urteil 🔴, die nicht erledigt sind."""
    berichte = reviewer_berichte(hauptordner, seit_ts)
    offen = []
    for i, (name, text) in enumerate(berichte):
        if urteil(text) != "🔴":
            continue
        if any(name in spaeter and urteil(spaeter) in ("🟢", "🟡") for _, spaeter in berichte[i + 1:]):
            continue
        if _simon_freigabe(hauptordner, name):
            continue
        grund = _erledigt_zeile(sorted({hauptordner, wurzel}), wurzel, name, kopf)
        if grund:
            offen.append((name, grund))
    return offen


BEFUND_HILFE = ("Beheben, Test dazu, committen; dann je Bericht eine Zeile in docs/BEFUNDE_ERLEDIGT.md "
         "(`- <Berichtsdatei> – <Commit> – Test: <Datei> – <was behoben>`) oder eine Nachprüfung (`reviewer` Modus "
         "nachpruefung) mit dem Dateinamen, die 🟢/🟡 meldet. Darf ein Befund bleiben, entscheidet Simon "
         "(Freigabe `befund` in .claude/freigaben.md, Geltung = Berichtsdatei, Grund mit seiner Antwort wörtlich).")


def befunde_pruefen(e, wurzel, hauptordner, basis):
    """Test-Schranke (Rolle projektleiter, Abschluss): offener 🔴 des Reviewers seit der Basis ist ein Fehler."""
    zeit = _git_befund(wurzel, "log", "-1", "--format=%ct", basis)
    if not zeit:
        return
    offen = offene_rote(hauptordner, wurzel, int(zeit), "HEAD")
    for name, grund in offen:
        e.f("Schwerer Befund offen: Reviewer-Bericht docs/pruefberichte/%s hat Urteil 🔴 (%s). %s" % (name, grund, BEFUND_HILFE))
    if not offen and any(urteil(t) == "🔴" for _, t in reviewer_berichte(hauptordner, int(zeit))):
        e.o("Reviewer-Urteile 🔴 seit der Basis sind erledigt (Nachprüfung, Behebung mit Test oder Simons Freigabe).")


def seit_abzweig(wurzel, kopf="HEAD"):
    """Zeitpunkt, ab dem Berichte zum aktuellen Zweig gehören: jüngster Abzweigpunkt von main/master (lokal oder
    origin). None, wenn kein Hauptzweig bekannt ist."""
    zeiten = []
    for ref in ("main", "master", "origin/main", "origin/master"):
        mb = _git_befund(wurzel, "merge-base", kopf, ref)
        if mb:
            t = _git_befund(wurzel, "log", "-1", "--format=%ct", mb)
            if t:
                zeiten.append(int(t))
    return max(zeiten) if zeiten else None


def hauptordner_von(wurzel):
    gemeinsam = _git_befund(wurzel, "rev-parse", "--path-format=absolute", "--git-common-dir")
    return os.path.dirname(gemeinsam.rstrip("/\\")) if gemeinsam else wurzel
