"""Test-Schranke: alle Änderungen gegenüber der Basis je Rolle prüfen (inkl. Tester-/Architekt-Vorarbeit)."""

import json
import os
import re
import subprocess

from .grundlagen import aenderungen, bereiche, datei_text, git, git_datei_text, neue_zeilen, sh
from .freigabe import FREIGABEN_PFAD, sichtbar
from .teamkonfig import nur_verschaerft
from .testinhalt import (
    LEERE_PRUEFUNG_JS, PRUEF_WORTE, SKIP_MUSTER, TESTKONFIG, TESTWERKZEUG_JS, TEST_FUNKTION, leere_python_tests,
    testkonfig_teile, testwerkzeug_eingriffe)


def ist_testdatei(bereich):
    return bereich in ("tests", "abnahme", "architektur", "referenz", "testkonfig")


VORARBEIT = re.compile(r"^(Tester|Architekt)-Vorarbeit\b", re.IGNORECASE)
VORARBEIT_BEREICHE = {"tester": ("tests", "testkonfig", "referenz", "abnahme"), "architekt": ("architektur",)}


def vorarbeit_dateien(e, wurzel, hauptordner, basis, team):
    """Dateien aus Tester- oder Architekt-Vorarbeit am Anfang des Pakets. Zählt nur, wenn (1) der Commit-Betreff
    mit „Tester-Vorarbeit“ bzw. „Architekt-Vorarbeit“ beginnt UND (2) der Projektleiter den Vorarbeit-Commit im
    Hauptordner unter .dev-team/vorarbeit/<voller Hash> eingetragen hat (für Entwickler gesperrt) – der Betreff
    allein beweist nichts. Die Dateien zählen nicht als Entwickler-Änderung, solange der Entwickler sie danach
    nicht mehr verändert hat. Vorarbeit nach dem ersten Entwickler-Commit zählt nicht."""
    ordner = os.path.join(hauptordner, ".dev-team", "vorarbeit")
    try:
        eingetragen = [n for n in os.listdir(ordner) if re.fullmatch(r"[0-9a-f]{40}", n)]
    except OSError:
        eingetragen = []
    r = sh(["git", "log", "--reverse", "--topo-order", "--no-merges", "--format=%H%x09%s", "%s..HEAD" % basis], wurzel)
    vorarbeit, letzter = {}, None
    for zeile in (r.stdout or "").splitlines():
        commit, _, betreff = zeile.partition("\t")
        m = VORARBEIT.match(betreff.strip())
        if not m:
            break
        if not any(sh(["git", "merge-base", "--is-ancestor", commit, h], wurzel).returncode == 0 for h in eingetragen):
            e.w("Commit %s heißt „%s“, ist aber nicht als Vorarbeit eingetragen (.dev-team/vorarbeit/<Hash>, "
                "macht der Projektleiter) – zählt als Entwickler-Änderung." % (commit[:10], betreff.strip()[:60]))
            break
        rolle = m.group(1).lower()
        for z in git(wurzel, "diff-tree", "--no-commit-id", "--name-status", "--no-renames", "-r", commit).splitlines():
            teile = z.split("\t")
            if len(teile) < 2:
                continue
            p = bereiche.norm(teile[-1])
            b = bereiche.bereich_von(p, team)
            if b not in VORARBEIT_BEREICHE[rolle] and b not in ("nachweis", "prozess"):
                e.f("%s-Vorarbeit %s ändert %s (Bereich %s) – Vorarbeit darf nur %s enthalten." % (
                    m.group(1), commit[:10], p, b, ", ".join(VORARBEIT_BEREICHE[rolle])))
                continue
            vorarbeit[p] = rolle
        letzter = commit
    if not letzter:
        return set()
    unveraendert = set()
    for p in vorarbeit:
        soll = sh(["git", "rev-parse", "-q", "--verify", "%s:%s" % (letzter, p)], wurzel).stdout.strip()
        ist = sh(["git", "hash-object", "--", p], wurzel).stdout.strip() if os.path.isfile(os.path.join(wurzel, p)) else ""
        if soll == ist:
            unveraendert.add(p)
    if unveraendert:
        e.w("Vorarbeit erkannt (bis %s): %d Datei(en) zählen nicht als Entwickler-Änderung." % (letzter[:10], len(unveraendert)))
    return unveraendert


def _erste_teamkonfig(wurzel, basis, pfad):
    """Wirklich neu (auch früher nie versioniert) und mit einem echten Testwerkzeug – sonst ließen sich so Regeln lockern."""
    r = subprocess.run(["git", "log", "-1", "--format=%h", basis, "--", pfad], cwd=wurzel, capture_output=True, text=True)
    if r.returncode or r.stdout.strip():
        return False
    try:
        befehl = str(json.loads(datei_text(wurzel, pfad) or "{}").get("testbefehl") or "")
    except (ValueError, AttributeError):
        return False
    return not befehl or bool(re.search(r"\b(?:pytest|unittest|vitest|jest|mocha|playwright|phpunit|gradlew?|mvn|npm (?:run )?test|"
                                        r"node --test|go test|cargo test|dotnet test)\b", befehl)) and not re.search(r"[;|&]|\becho\b", befehl)


def pruefe_diff(e, wurzel, basis, rolle, team, fg, hauptordner=None, pr_fg=None):
    """fg: Freigabe (gilt nur für ihre Pfade/Prüfungen). Rolle 'merge' = Entwickler-Regeln
    für den zusammengeführten Stand im Hauptordner, ohne die Unterlagen des Projektleiters."""
    entwickler_rolle = rolle in ("entwickler", "merge")
    hauptordner = hauptordner or wurzel
    vorarbeit = vorarbeit_dateien(e, wurzel, hauptordner, basis, team) if entwickler_rolle else set()
    liste = aenderungen(wurzel, basis)
    if not liste:
        e.o("Keine Dateiänderungen gegenüber %s." % basis[:10])
    for status, pfad in liste:
        p = bereiche.norm(pfad)
        bereich = bereiche.bereich_von(p, team)
        if p.startswith(".dev-team/"):
            continue
        entwicklerregeln = entwickler_rolle and p not in vorarbeit
        if entwicklerregeln and pr_fg is not None and rolle == "merge":
            if p == FREIGABEN_PFAD and pr_fg.nur_angehaengt:
                continue  # angehängte Zeilen prüft pr_freigaben()
            if status in "MD" and (ist_testdatei(bereich) or bereich in ("regeln", "lastenheft")) \
                    and bereich != "testkonfig" and pr_fg.deckt_pfad(p, bereich):
                sichtbar(e, "Teständerung mit Freigabe: %s %s – %s" % (
                    p, "geändert" if status == "M" else "gelöscht", pr_fg.zeile_fuer(p, bereich)))
                entwicklerregeln = False
        if bereich in ("nachweis",) or (rolle == "merge" and bereich == "prozess"):
            continue
        if bereich == "referenz" and status in "MD":
            pr_deckt = pr_fg is not None and rolle == "merge" and pr_fg.deckt_pfad(p, bereich)
            (e.w if fg.deckt(p) or pr_deckt else e.f)("Referenzfall %s %s%s" % (
                p, "geändert" if status == "M" else "gelöscht",
                fg.text(p) or (" – Freigabe: " + pr_fg.zeile_fuer(p, bereich) if pr_deckt else
                               " (nur mit Simons Freigabe für genau diesen Pfad)")))
        if ist_testdatei(bereich) and status == "D" and bereich != "referenz":
            pr_deckt = pr_fg is not None and rolle == "merge" and pr_fg.deckt_pfad(p, bereich)
            (e.w if fg.deckt(p) or pr_deckt else e.f)("Testdatei gelöscht: %s%s" % (
                p, fg.text(p) or (" – Freigabe: " + pr_fg.zeile_fuer(p, bereich) if pr_deckt else "")))
        if ist_testdatei(bereich) and status in "AM":
            for zeile in neue_zeilen(wurzel, basis, p):
                for muster in SKIP_MUSTER:
                    if re.search(muster, zeile):
                        e.f("Test übersprungen/exklusiv in %s: %s" % (p, zeile.strip()[:120]))
                        break
        if ist_testdatei(bereich) and status == "A" and bereich != "referenz":
            pfad_abs = os.path.join(wurzel, p)
            try:
                with open(pfad_abs, encoding="utf-8", errors="replace") as f:
                    inhalt = f.read()
            except OSError:
                inhalt = ""
            if TEST_FUNKTION.search(inhalt) and not PRUEF_WORTE.search(inhalt):
                e.f("Neue Testdatei ohne eine einzige Prüfung (assert/expect …): %s" % p)
        if ist_testdatei(bereich) and status in "AM" and bereich != "referenz":
            try:
                with open(os.path.join(wurzel, p), encoding="utf-8", errors="replace") as f:
                    inhalt = f.read()
            except OSError:
                inhalt = ""
            if p.endswith(".py"):
                for b in leere_python_tests(inhalt):
                    e.f("Test ohne echte Prüfung in %s: %s" % (p, b))
                for b in testwerkzeug_eingriffe(inhalt):
                    e.f("Eingriff in das Testwerkzeug in %s: %s" % (p, b))
            elif re.search(r"\.(m?[jt]sx?|cjs)$", p):
                for zeile in neue_zeilen(wurzel, basis, p):
                    if TESTWERKZEUG_JS.search(zeile):
                        e.f("Eingriff in das Testwerkzeug in %s: %s" % (p, zeile.strip()[:120]))
            for zeile in neue_zeilen(wurzel, basis, p):
                if LEERE_PRUEFUNG_JS.search(zeile):
                    e.f("Prüfung, die immer stimmt, in %s: %s" % (p, zeile.strip()[:120]))
        if bereich == "teamkonfig" and status == "M" and not entwickler_rolle and nur_verschaerft(git_datei_text(wurzel, basis, p), datei_text(wurzel, p)):
            e.w("Dev-Team-Einstellungen nur verschärft (Prüfbefehle ergänzt bzw. Kontextgrenzen) – ohne Freigabe erlaubt.")
        elif bereich == "teamkonfig" and status == "A" and rolle == "solo" and _erste_teamkonfig(wurzel, basis, p):
            e.w("Dev-Team-Einstellungen neu angelegt – es gab vorher keine Regeln, die gelockert werden könnten.")
        elif bereich == "teamkonfig" and status in "AMD":
            (e.w if fg.deckt(".claude/dev-team.json") else e.f)(
                "Dev-Team-Einstellungen (.claude/dev-team.json) geändert%s." % (
                    fg.text(".claude/dev-team.json") or
                    " – Testbefehl und Prüfregeln dürfen sich nur mit Simons Freigabe ändern"))
        if TESTKONFIG.search(p) and status in "AMD":
            e.w("Testkonfiguration geändert (%s): Reviewer prüft, dass keine Tests ausgeschlossen werden." % p)
        if entwicklerregeln and status in "AM" and (p.endswith("pyproject.toml") or p.endswith("package.json")):
            vorher = testkonfig_teile(p, git_datei_text(wurzel, basis, p))
            jetzt = testkonfig_teile(p, datei_text(wurzel, p))
            if status == "M" and vorher != jetzt and not fg.deckt(p):
                e.f("Testeinstellungen in %s geändert (Testauswahl, Testskripte). Das darf nur der Tester." % p)
            elif status == "A" and jetzt and re.search(r"deselect|ignore|addopts|testpaths|-k |testPathIgnore|"
                                                        r"exclude|--grep|only|skip", jetzt):
                e.w("Neue %s mit Testauswahl-Einstellungen: Reviewer prüft, dass keine Tests ausgeschlossen werden." % p)
        if entwicklerregeln and bereich == "testkonfig" and status in "AMD":
            e.f("Testkonfiguration %s %s (Testkonfiguration legt und ändert nur der Tester an)." % (
                p, {"A": "angelegt", "M": "geändert"}.get(status, "gelöscht")))
        if entwicklerregeln:
            if ist_testdatei(bereich) and status in "MD":
                e.f("Entwickler hat bestehende Testdatei %s %s." % (p, "geändert" if status == "M" else "gelöscht"))
            if bereich in ("architektur", "abnahme", "referenz") and status == "A":
                e.f("Entwickler hat %s angelegt (Bereich %s gehört ihm nicht)." % (p, bereich))
            if bereich in ("regeln", "lastenheft", "prozess", "konfig", "gesperrt"):
                e.f("Entwickler hat %s geändert (Bereich %s gehört ihm nicht)." % (p, bereich))
        if rolle == "solo" and ist_testdatei(bereich) and status == "M" and bereich != "referenz":
            e.w("Bestehender Test geändert: %s – der Reviewer prüft am Abschnittsende, ob eine Anforderung das verlangt "
                "und der Test nicht schwächer wurde." % p)
        if rolle == "tester" and bereich == "code":
            e.f("Tester hat Programmcode geändert: %s" % p)
    return liste
