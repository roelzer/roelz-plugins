#!/usr/bin/env python3
"""Test-Schranke des Dev-Teams: „Alle Tests grün“ mechanisch nachweisen.

Prüft gegen einen Basis-Commit:
  1. Kein Test wurde übersprungen oder exklusiv gestellt (skip/only/xit/...) – in neu
     hinzugefügten Zeilen von Testdateien.
  2. Keine Referenzfälle geändert oder gelöscht (ohne ausdrückliche Freigabe).
  3. Keine Testdateien gelöscht (ohne Freigabe).
  4. Rolle entwickler: keine bestehenden Tests, Architekturtests, Abnahmetests,
     Fachregeln, Lastenheft oder Projektunterlagen geändert.
  5. Rolle tester: kein Programmcode geändert.
  6. Testbefehl aus .claude/dev-team.json läuft mit Exit 0, es wurden Tests gefunden,
     und (falls ein Zählmuster hinterlegt ist) sind es nicht weniger als beim letzten
     grünen Lauf.
  7. Zusatzbefehle (Lint, Build, Architekturtests …) laufen mit Exit 0.
  8. Rolle projektleiter: kein offener 🔴-Bericht des Reviewers seit der Basis (schranke/befunde.py, seit 3.64).

Aufruf (im Projekt- oder Worktree-Ordner):
  python3 pruefe_tests.py --basis <commit> [--rolle entwickler|tester|reviewer|projektleiter]
                          [--ohne-lauf] [--schnell] [--auslieferung] [--freigabe "Grund, von Simon bestätigt"]
  --schnell: Schnellprüfung in der Aufbau-Phase (Solo). Diff-, Sicherheits- und Abhängigkeitsprüfung wie immer,
  statt des vollen Testbefehls nur 'schnelltestbefehl' (falls eingetragen). Nie ein Grün-Nachweis – den liefert
  erst die volle Schranke in der Fertigstellung.
Exit 0 = OK, Exit 1 = mindestens ein FEHLER. Ändert keine Projektdateien (außer dem
Nachweis docs/TESTNACHWEIS.md und .dev-team/letzter-gruener-lauf.json im Hauptordner).
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

# Die Prüfungen stehen im Paket schranke/ (ein Modul je Prüfungsart). Hier: Aufruf, Ablauf und Ausgabe.
# Alle Namen werden weiter hier angeboten, damit Tests und andere Skripte (abnahme_pruefsummen.py,
# geschuetzt_schreiben.py) unverändert funktionieren.
if os.path.dirname(os.path.abspath(__file__)) not in sys.path:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from schranke.grundlagen import (  # noqa: F401,E402
    Ergebnis, HIER, MANIFESTE, PLUGIN, _spec, aenderungen,
    bereiche, datei_text, git, git_datei_text, lade_konfig, lade_team,
    neue_zeilen, sh)
from schranke.testinhalt import (  # noqa: F401,E402
    LEERE_PRUEFUNG_JS, PRUEF_WORTE, SKIP_MUSTER, TESTKONFIG, TESTWERKZEUG_JS, TESTWERKZEUG_NAMEN,
    TEST_FUNKTION, _ist_konstant_wahr, _ist_pruefung, _wurzelname, leere_python_tests, testkonfig_teile,
    testwerkzeug_eingriffe)
from schranke.freigabe import (  # noqa: F401,E402
    _DATUM, _WORTLAUT, _zu_breit, FACHLICH, FREIGABEN_PFAD, PR_BEREICHE, PRUEFSUMMEN, Freigabe, PrFreigabe, im_github_lauf, pr_freigaben,
    pruefe_freigabe, sichtbar)
from schranke.teamkonfig import (  # noqa: F401,E402
    FREI_EINSTELLBAR, NUR_STRENGER, VERSCHAERFBAR, _budget, _mutation_echt, _rang, nur_verschaerft)
from schranke.diff import (  # noqa: F401,E402
    VORARBEIT, VORARBEIT_BEREICHE, _erste_teamkonfig, ist_testdatei, pruefe_diff, vorarbeit_dateien)
from schranke.abnahme import (  # noqa: F401,E402
    TESTNAME_JS, _testnamen, abdeckung_pruefen, pruefsummen_pruefen)
from schranke.teamplan import (  # noqa: F401,E402
    ANALYSE_JE_SPRACHE, DATENWEG_MUSTER, OBERFLAECHE_ENDUNGEN, RISIKO_MUSTER, ROLLEN, _auftragsbeginn, _berichte_seit,
    analyse_pruefen, teamplan_pruefen)
from schranke.befunde import (  # noqa: F401,E402
    BEFUND_HILFE, COMMIT_MUSTER, ERLEDIGT_DATEI, REVIEWER_BERICHT, TESTPFAD, URTEIL_AMPEL, URTEIL_WORT, _bericht_zeit,
    _auftraggeber_muster, _ein_zeichen, _erledigt_zeile, _git_befund, _lies_bericht, _simon_freigabe, befunde_pruefen,
    hauptordner_von, offene_rote, reviewer_berichte, seit_abzweig, urteil)
from schranke.sicherheit import (  # noqa: F401,E402
    sicherheit_pruefen)
from schranke.betriebsprobe import (  # noqa: F401,E402
    ABLAUF, ANLEITUNG, DATEI, OHNE_CODE, SCHRITTE, _git, _zeilen, _zeitpunkt, betriebsprobe_pruefen,
    ist_betriebs_app, probe_fehler)
from schranke.testlauf import (  # noqa: F401,E402
    UEBERSPRUNGEN_STANDARD, lauf, letzter_lauf_pfad, schnelllauf)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--basis", required=True)
    a.add_argument("--rolle", default="projektleiter",
                   choices=["entwickler", "merge", "tester", "reviewer", "projektleiter", "architekt", "solo"])
    a.add_argument("--ohne-lauf", action="store_true")
    a.add_argument("--schnell", action="store_true",
                   help="Schnellprüfung in der Aufbau-Phase: nur schnelltestbefehl, nie ein Grün-Nachweis")
    a.add_argument("--auslieferung", action="store_true",
                   help="Ende von Phase B bzw. vor dem Merge nach main: Betriebsprobe ist Pflicht (sonst nur Warnung)")
    a.add_argument("--freigabe", action="append", default=[],
                   help="Stichwort aus .claude/freigaben.md; mehrfach oder mit Komma getrennt möglich")
    arg = a.parse_args()
    if arg.schnell and arg.rolle != "solo":
        print("FEHLER: --schnell gibt es nur in der Aufbau-Phase (Rolle solo). Rolle %s braucht die volle Schranke."
              % arg.rolle)
        sys.exit(1)

    e = Ergebnis()
    try:
        wurzel = git(os.getcwd(), "rev-parse", "--show-toplevel").strip()
        gemeinsam = git(wurzel, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        eigen = git(wurzel, "rev-parse", "--path-format=absolute", "--git-dir").strip()
        hauptordner = os.path.dirname(gemeinsam.rstrip("/\\"))
        ist_worktree = os.path.normcase(gemeinsam) != os.path.normcase(eigen)
        basis = git(wurzel, "rev-parse", "--verify", arg.basis + "^{commit}").strip()
    except RuntimeError as fehler:
        print("FEHLER: Git-Prüfung nicht möglich: %s" % fehler)
        sys.exit(1)

    team = lade_team()
    konfig, _ = lade_konfig(wurzel, hauptordner)
    fg = Freigabe()
    for stichwort in [w.strip() for f in arg.freigabe for w in f.split(",") if w.strip()]:
        fg = fg.dazu(pruefe_freigabe(e, hauptordner, stichwort))
    freigabe = fg.zeile
    if ist_worktree and arg.rolle == "entwickler":
        haupt_kopf = git(hauptordner, "rev-parse", "HEAD").strip()
        abzweig = sh(["git", "merge-base", "HEAD", haupt_kopf], wurzel).stdout.strip()
        if abzweig and basis != abzweig:
            e.f("Basis %s ist nicht der Abzweigpunkt dieses Pakets (%s). Die Schranke prüft immer das "
                "ganze Paket ab dem Abzweigpunkt." % (basis[:10], abzweig[:10]))
    if konfig is None:
        e.f("Keine .claude/dev-team.json gefunden (Projekt nicht im Dev-Team aufgenommen).")

    # Freigaben im Pull Request nur im GitHub-Lauf: lokal gibt es Vorarbeit und --freigabe, dort bleibt
    # .claude/freigaben.md für die Merge-Rolle gesperrt (Gegenprobe F4).
    pr_fg = pr_freigaben(e, wurzel, basis, team) if arg.rolle == "merge" and im_github_lauf() else None
    liste = pruefe_diff(e, wurzel, basis, arg.rolle, team, fg, hauptordner, pr_fg)
    if any(MANIFESTE.search(bereiche.norm(p)) for _, p in liste or []):
        abh = sh([sys.executable, "-X", "utf8", os.path.join(PLUGIN, "scripts", "pruefe_abhaengigkeiten.py"),
                  "--basis", basis], wurzel)
        letzte = "\n".join(((abh.stdout or "") + (abh.stderr or "")).strip().splitlines()[-12:])
        if abh.returncode != 0:
            e.f("Abhängigkeits-Schranke (automatisch, weil Manifest/Lockfile geändert):\n%s" % letzte)
        else:
            e.o("Abhängigkeits-Schranke grün (automatisch).")
    sicherheit_pruefen(e, wurzel, basis, arg.rolle, konfig, fg)
    if basis == git(wurzel, "rev-parse", "HEAD").strip() and arg.rolle in ("projektleiter", "merge", "reviewer"):
        e.w("Basis = aktueller Stand: Es werden keine Änderungen geprüft, nur der Testlauf.")
    if (konfig or {}).get("profil") == "fachsoftware" and arg.rolle == "projektleiter" and not any(
            re.search(r"(^|[\s/\\])(mutationstest\.py|mutmut|stryker|cosmic-ray|pitest|mutpy)(\s|$)", str(z), re.I)
            for z in list((konfig or {}).get("zusatzbefehle") or []) + list((konfig or {}).get("meilensteinbefehle") or [])):
        (e.w if fg.deckt("mutation") else e.f)(
            "Profil fachsoftware ohne Mutationstest in 'meilensteinbefehle': Die Testqualität des Berechnungskerns "
            "wird nicht gemessen. Eintragen (z. B. python3 ${DEV_TEAM_PLUGIN}/scripts/mutationstest.py --dateien "
            "<Kern> --schwelle 70) – das darf der Projektleiter selbst (Verschärfung, keine Freigabe nötig).%s" % fg.text("mutation"))
    if (konfig or {}).get("ki_lesbar") is True and arg.rolle in ("projektleiter", "merge") and not any(
            "ki_lesbar.py" in str(z) and "--pruefen" in str(z) for z in (konfig or {}).get("zusatzbefehle") or []):
        e.f("ki_lesbar ist an, aber die Prüfung fehlt in 'zusatzbefehle'. Eintragen: "
            "python3 ${DEV_TEAM_PLUGIN}/scripts/ki_lesbar.py --pruefen – das darf der Projektleiter selbst "
            "(Verschärfung). Standard: wissen/ki-lesbar.md.")
    if arg.rolle == "merge":
        eltern = git(wurzel, "rev-list", "--parents", "-n", "1", "HEAD").split()
        if len(eltern) < 3:
            e.f("HEAD ist kein Merge-Commit. Zusammenführen nur mit 'git merge --no-ff', sonst prüft --basis HEAD^1 "
                "nur den letzten Commit des Pakets.")
    for zeile in pruefsummen_pruefen(e, hauptordner, wurzel, fg.dazu(pr_fg) if pr_fg is not None else fg,
                                     arg.rolle) or []:
        freigabe = (freigabe + " ; " if freigabe else "") + zeile
    if arg.rolle == "projektleiter":
        abdeckung_pruefen(e, wurzel, hauptordner, konfig, fg)
        teamplan_pruefen(e, wurzel, hauptordner, basis, konfig, fg)
        befunde_pruefen(e, wurzel, hauptordner, basis)
        betriebsprobe_pruefen(e, wurzel, konfig, fg, arg.auslieferung)
        if os.path.isfile(os.path.join(hauptordner, ".dev-team", "plugin-version")):
            analyse_pruefen(e, wurzel, konfig)
    wt_ordner = os.path.join(wurzel, ".claude", "worktrees")
    if not ist_worktree and os.path.isdir(wt_ordner) and os.listdir(wt_ordner):
        e.w("Im Hauptordner liegen Entwickler-Worktrees (.claude/worktrees/). Der Testbefehl darf sie "
            "nicht mit erfassen, sonst laufen fremde oder doppelte Tests (z. B. Testpfad auf tests/ begrenzen).")
    zahl = None
    if arg.schnell:
        schnelllauf(e, wurzel, konfig)
    elif arg.ohne_lauf:
        e.w("Tests wurden in diesem Aufruf NICHT ausgeführt (--ohne-lauf) – kein Grün-Nachweis.")
    else:
        zahl = lauf(e, wurzel, hauptordner, konfig, ist_worktree, fg, arg.rolle)

    commit = git(wurzel, "rev-parse", "--short", "HEAD").strip()
    for t in e.ok:
        print("OK:      " + t)
    for t in e.warnungen:
        print("WARNUNG: " + t)
    for t in e.fehler:
        print("FEHLER:  " + t)
    gruen = not e.fehler and not arg.ohne_lauf and not arg.schnell
    print("\nERGEBNIS: %s (Rolle %s, Basis %s, Stand %s%s)" % (
        "OK – alles grün" if gruen else (
            "NICHT OK" if e.fehler else
            "OK – Schnellprüfung (Aufbau), kein Grün-Nachweis" if arg.schnell else "OK – Diff-Prüfung ohne Testlauf"),
        arg.rolle, basis[:10], commit, ", Worktree" if ist_worktree else ""))

    if gruen and ist_worktree and arg.rolle == "entwickler":
        sauber = not git(wurzel, "status", "--porcelain").strip()
        if sauber:
            try:
                ordner = os.path.join(hauptordner, ".dev-team", "schranke-ok")
                os.makedirs(ordner, exist_ok=True)
                voll = git(wurzel, "rev-parse", "HEAD").strip()
                with open(os.path.join(ordner, voll), "w", encoding="utf-8") as f:
                    f.write("%s basis=%s\n" % (datetime.now().isoformat(timespec="minutes"), basis))
                print("Nachweis für Commit %s hinterlegt." % voll[:10])
            except OSError:
                pass
        else:
            print("Hinweis: Worktree hat nicht committete Änderungen – erst committen, dann Schranke erneut, "
                  "sonst gilt das Paket nicht als fertig.")

    if gruen and not ist_worktree:
        # Grün-Nachweis für den Stand im Hauptordner (z. B. nach einem Merge). Der nächste Entwickler-Worktree
        # startet genau hier und spart sich dann den vollen Ausgangslauf (worktree_vorbereiten.py). Nur wenn
        # außer Prozessdateien unter docs/ nichts uncommittet ist – sonst wurde nicht der Commit geprüft.
        offen = [z[3:] for z in git(wurzel, "status", "--porcelain").splitlines() if z.strip()]
        if all(o.startswith("docs/") for o in offen):
            try:
                ordner = os.path.join(hauptordner, ".dev-team", "gruen")
                os.makedirs(ordner, exist_ok=True)
                voll = git(wurzel, "rev-parse", "HEAD").strip()
                with open(os.path.join(ordner, voll), "w", encoding="utf-8") as f:
                    f.write("%s rolle=%s bestanden=%s\n" % (datetime.now().isoformat(timespec="minutes"), arg.rolle,
                                                            zahl if zahl is not None else "?"))
            except OSError:
                pass

    if not ist_worktree and not arg.ohne_lauf and not arg.schnell:
        try:
            docs = os.path.join(hauptordner, "docs")
            if os.path.isdir(docs):
                nachweis = os.path.join(docs, "TESTNACHWEIS.md")
                neu = not os.path.exists(nachweis)
                with open(nachweis, "a", encoding="utf-8") as f:
                    if neu:
                        f.write("# Testnachweis\n\nAutomatisch von der Test-Schranke geschrieben.\n\n"
                                "| Zeit | Stand | Rolle | Ergebnis | bestanden | Fehler | Freigabe |\n|---|---|---|---|---|---|---|\n")
                    f.write("| %s | %s | %s | %s | %s | %d | %s |\n" % (
                        datetime.now().strftime("%Y-%m-%d %H:%M"), commit, arg.rolle,
                        "🟢" if gruen else "🔴", zahl if zahl is not None else "?", len(e.fehler),
                        freigabe.replace("|", "/")[:80] if freigabe else "–"))
            if gruen and zahl is not None:
                os.makedirs(os.path.dirname(letzter_lauf_pfad(hauptordner)), exist_ok=True)
                with open(letzter_lauf_pfad(hauptordner), "w", encoding="utf-8") as f:
                    json.dump({"bestanden": zahl, "commit": commit,
                               "zeit": datetime.now().isoformat(timespec="minutes")}, f)
        except OSError:
            pass
    sys.exit(1 if e.fehler else 0)


if __name__ == "__main__":
    main()
