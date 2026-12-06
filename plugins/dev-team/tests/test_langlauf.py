"""Langer Auftrag über mehrere Tage (3.65): Budget-Stufe „lang“, Weitermachen nach Abbruch, Zweigschutz in Projekten.

Simon, 06.12.2026: „Ich schreibe rein, ich brauche die und die Software, und er baut drei Tage durch, dann ist es
fertig.“ Ohne KI, ohne Netz (gh ist eine Attrappe im Suchpfad).
    python3 -m pytest -q plugins/dev-team/tests/test_langlauf.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPTE = os.path.join(PLUGIN, "scripts")
sys.path.insert(0, SKRIPTE)
import budget  # noqa: E402
import weitermachen  # noqa: E402
import zweigschutz  # noqa: E402


def git(ordner, *args):
    return subprocess.run(["git", "-C", ordner, *args], check=True, capture_output=True, text=True,
                          env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}).stdout.strip()


def schreibe(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


class BudgetLang(unittest.TestCase):
    def setUp(self):
        self.p = tempfile.mkdtemp(prefix="lang-")
        schreibe(os.path.join(self.p, ".claude", "dev-team.json"), json.dumps({"agentenlaeufe_max": 25}))

    def tearDown(self):
        shutil.rmtree(self.p, ignore_errors=True)

    def datei(self):
        return open(os.path.join(self.p, ".dev-team", "budget"), encoding="utf-8").read().strip()

    def test_ausdruecklich_mehrtaegig_wird_lang(self):
        for text in ("Ich brauche eine Lagerverwaltung – er baut drei Tage durch, dann ist es fertig.",
                     "Mehrtägiger Auftrag: Vereinsverwaltung", "Budget: lang", "3 Tage am Stück bauen"):
            shutil.rmtree(os.path.join(self.p, ".dev-team"), ignore_errors=True)
            self.assertIn("lang", budget.merken(self.p, text) or "", text)
            self.assertEqual(self.datei(), "lang")
            self.assertEqual(budget.budget(self.p)[0], budget.STANDARD["lang"])

    def test_normaler_auftrag_bleibt_normal(self):
        for text in ("Bau mir ein Werkzeug für Stundenzettel.", "Bitte in drei Tagen fertig machen.",
                     "Das ging zwei Tage lang nicht."):
            self.assertIsNone(budget.merken(self.p, text), text)
        self.assertFalse(os.path.exists(os.path.join(self.p, ".dev-team", "budget")))
        self.assertEqual(budget.budget(self.p)[0], 25)

    def test_lang_gilt_nie_als_projekt_standard(self):
        schreibe(os.path.join(self.p, ".claude", "dev-team.json"), json.dumps({"agentenlaeufe_max": "lang"}))
        self.assertEqual(budget.budget(self.p)[0], budget.STANDARD["app"])

    def test_zahl_geht_vor_lang_und_harte_grenze(self):
        budget.merken(self.p, "mehrtägig, Budget: höchstens 40 Agentenläufe")
        self.assertEqual(self.datei(), "40")
        budget.merken(self.p, "Budget: höchstens 5000 Agentenläufe")
        self.assertEqual(budget.budget(self.p)[0], budget.HARTE_GRENZE)
        schreibe(os.path.join(self.p, ".dev-team", "budget"), "99999\n")
        self.assertEqual(budget.budget(self.p)[0], budget.HARTE_GRENZE)

    def test_wiederholung_setzt_zaehlung_nicht_zurueck(self):
        budget.merken(self.p, "drei Tage durch")
        pfad = os.path.join(self.p, ".dev-team", "budget")
        os.utime(pfad, (1000, 1000))
        self.assertIsNone(budget.merken(self.p, "weiter, ist ja mehrtägig"))
        self.assertEqual(int(os.path.getmtime(pfad)), 1000)

    def test_fortschritt_je_abschnitt_und_obergrenze(self):
        m = budget.STANDARD["lang"]
        self.assertEqual(budget.meldung(m // 4, m, "tester", lang=True)[0], 25)
        self.assertIn("SITZUNGSUEBERGABE", budget.meldung(m // 2, m, "tester", lang=True)[1])
        self.assertEqual(budget.meldung(m // 4 + 1, m, "tester", lang=True)[0], 0)
        self.assertEqual(budget.meldung(m // 4, m, "tester")[0], 0)   # normale Stufe: keine Zwischenmeldung
        self.assertTrue(budget.meldung(m + 1, m, "tester", lang=True)[2])   # über dem Budget gesperrt
        self.assertFalse(budget.meldung(m + 1, m, "reviewer", lang=True)[2])

    def test_hook_sperrt_auch_bei_lang(self):
        budget.merken(self.p, "Budget: lang")
        ab = int(os.path.getmtime(os.path.join(self.p, ".dev-team", "budget")))
        with open(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"), "w") as f:
            for _ in range(budget.STANDARD["lang"]):
                f.write(json.dumps({"ereignis": "start", "ts": ab + 1, "agent": "tester"}) + "\n")
        code, _ = budget.hook(self.p, "dev-team:entwickler", jetzt=ab + 2)
        self.assertEqual(code, 3)


class Weitermachen(unittest.TestCase):
    """Künstlich abgebrochener kleiner Auftrag: Limit mitten im Paket, frischer Container ohne .dev-team/."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="weiter-")
        self.p = os.path.join(self.tmp, "projekt")
        os.makedirs(self.p)
        git(self.p, "init", "-q", "-b", "main")
        schreibe(os.path.join(self.p, ".gitignore"), ".dev-team/\n")
        schreibe(os.path.join(self.p, ".claude", "dev-team.json"), json.dumps({"agentenlaeufe_max": 25}))
        schreibe(os.path.join(self.p, "docs", "ZIEL.md"),
                 "# Ziel\n\nStatus: offen\nBudget: lang\nWeck-Termin: keiner (Laptop)\n\n## Simons Auftrag (wörtlich)\n"
                 "> Ich brauche eine Stundenerfassung, er baut drei Tage durch.\n\n## Aufgaben\n"
                 "- [x] Erfassen\n- [ ] Monatsauswertung als CSV\n- [ ] Export für die Lohnabrechnung\n")
        schreibe(os.path.join(self.p, "docs", "STATUS.md"),
                 "# Status\n\n> **Jetzt:** P2 im Bau · **Als Nächstes:** P2 fertig, dann P3 Export · **Fortschritt:** 1 von 3\n")
        schreibe(os.path.join(self.p, "docs", "SITZUNGSUEBERGABE.md"),
                 "# Sitzungsübergabe\n\n**Durchlauf:** an\n\n## Nächster Schritt\nP2 (Monatsauswertung) vom Zweig "
                 "dev-team/p2 fertig bauen, dann Review.\n\n## Pakete\n")
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", "Plan freigegeben")
        git(self.p, "checkout", "-q", "-b", "dev-team/stunden")
        git(self.p, "branch", "dev-team/p2")
        git(self.p, "checkout", "-q", "dev-team/p2")
        schreibe(os.path.join(self.p, "src", "auswertung.py"), "def monat():\n    pass\n")
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", "P2 halb fertig")
        git(self.p, "checkout", "-q", "dev-team/stunden")
        # Abbruch: Entwickler gestartet, nie beendet (Limit); danach ist der Container weg – hier: Zählerdatei bleibt
        # nur für die Agenten-Prüfung, das Budget fehlt.
        schreibe(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"),
                 json.dumps({"ereignis": "start", "ts": int(time.time()) - 600, "agent": "entwickler"}) + "\n")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_kasten_nennt_naechsten_schritt_pakete_und_abgebrochene(self):
        text = weitermachen.kasten(self.p)
        self.assertIn("Monatsauswertung als CSV", text)          # nächster offener Haken
        self.assertIn("dev-team/p2 fertig bauen", text)          # nächster Schritt aus der Übergabe
        self.assertIn("P2 fertig, dann P3 Export", text)         # Kasten in STATUS
        self.assertIn("dev-team/p2 (1 Commit", text)             # offenes Paket aus git
        self.assertIn("entwickler ×1", text)                     # vom Limit abgebrochen
        self.assertIn("fortsetzen", text)

    def test_budget_lang_kommt_im_frischen_container_zurueck(self):
        self.assertFalse(os.path.exists(os.path.join(self.p, ".dev-team", "budget")))
        text = weitermachen.kasten(self.p)
        self.assertIn("wiederhergestellt: lang", text)
        self.assertEqual(budget.budget(self.p)[0], budget.STANDARD["lang"])

    def test_ohne_offenen_auftrag_still(self):
        os.remove(os.path.join(self.p, "docs", "SITZUNGSUEBERGABE.md"))
        schreibe(os.path.join(self.p, "docs", "ZIEL.md"), "# Ziel\n\nStatus: erfüllt\n")
        self.assertEqual(weitermachen.kasten(self.p), "")

    def test_sitzungsstart_zeigt_den_kasten(self):
        r = subprocess.run(["bash", os.path.join(SKRIPTE, "sitzungsstart.sh")], input='{"source":"startup"}',
                           capture_output=True, text=True, timeout=60,
                           env={**os.environ, "CLAUDE_PLUGIN_ROOT": PLUGIN, "CLAUDE_PROJECT_DIR": self.p,
                                "HOME": self.tmp, "CLAUDE_CODE_REMOTE": ""})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Weitermachen – Stand des unterbrochenen Auftrags", r.stdout)
        self.assertIn("dev-team/p2 fertig bauen", r.stdout)
        self.assertIn("Durchlauf wieder eingeschaltet", r.stdout)
        self.assertTrue(os.path.isfile(os.path.join(self.p, ".dev-team", "durchlauf")))


GH = r'''#!/usr/bin/env python3
import json, os, sys
log = os.environ["ZS_LOG"]
args = sys.argv[1:]
eingabe = sys.stdin.read() if "--input" in args else ""
with open(log, "a") as f:
    f.write(json.dumps({"args": args, "eingabe": eingabe}) + "\n")
fall = os.environ.get("ZS_FALL", "leer")
if fall == "gratis":
    sys.stderr.write("gh: Upgrade to GitHub Pro or make this repository public to enable this feature. (HTTP 403)\n")
    sys.exit(1)
if fall == "rechte":
    sys.stderr.write("gh: Must have admin rights to Repository. (HTTP 403)\n")
    sys.exit(1)
pfad = [a for a in args if a.startswith("repos/")][0]
if pfad.endswith("/rulesets") and "-X" not in args:
    print(json.dumps([] if fall == "leer" else [{"id": 7, "name": "Dev-Team: Hauptzweig schützen"}]))
elif pfad.endswith("/rulesets/7") and "-X" not in args:
    regeln = [{"type": "deletion"}, {"type": "non_fast_forward"}, {"type": "pull_request", "parameters": {"required_approving_review_count": 1}}]
    if fall == "vollstaendig":
        regeln.append({"type": "required_status_checks", "parameters": {"required_status_checks": [{"context": "schranken"}]}})
    print(json.dumps({"id": 7, "name": "Dev-Team: Hauptzweig schützen", "target": "branch", "enforcement": "active",
                      "bypass_actors": [], "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
                      "rules": regeln}))
else:
    print(json.dumps({"id": 7}))
'''


class Zweigschutz(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="zweigschutz-")
        self.p = os.path.join(self.tmp, "projekt")
        os.makedirs(os.path.join(self.p, "docs"))
        git(self.p, "init", "-q", "-b", "main")
        git(self.p, "remote", "add", "origin", "https://github.com/probe/projekt.git")
        schreibe(os.path.join(self.p, "docs", "OFFENE_FRAGEN.md"),
                 "# Offene Fragen\n\n## Fragen an Simon\n\n## Nur Simon\nWas nur ein Mensch tun kann.\n\n- [ ] Konto anlegen\n")
        bin_ = os.path.join(self.tmp, "bin")
        os.makedirs(bin_)
        schreibe(os.path.join(bin_, "gh"), GH)
        os.chmod(os.path.join(bin_, "gh"), 0o755)
        self.log = os.path.join(self.tmp, "gh.log")
        self.alt = dict(os.environ)
        os.environ.update(PATH=bin_ + os.pathsep + os.environ["PATH"], ZS_LOG=self.log, ZS_FALL="leer")

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.alt)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def aufrufe(self):
        if not os.path.exists(self.log):
            return []
        return [json.loads(z) for z in open(self.log)]

    def gesendet(self):
        return [json.loads(a["eingabe"]) for a in self.aufrufe() if a["eingabe"]]

    def test_neu_mit_pflicht_check(self):
        schreibe(os.path.join(self.p, ".github", "workflows", "dev-team.yml"), "name: x\n")
        code, text = zweigschutz.einrichten(self.p)
        self.assertEqual(code, 0, text)
        self.assertIn("eingerichtet", text)
        satz = self.gesendet()[0]
        self.assertEqual(satz["enforcement"], "active")
        self.assertEqual(satz["bypass_actors"], [])
        self.assertEqual(satz["conditions"]["ref_name"]["include"], ["~DEFAULT_BRANCH"])
        typen = {r["type"]: r for r in satz["rules"]}
        self.assertEqual(set(typen), {"deletion", "non_fast_forward", "pull_request", "required_status_checks"})
        self.assertEqual(typen["pull_request"]["parameters"]["required_approving_review_count"], 0)
        self.assertEqual(typen["required_status_checks"]["parameters"]["required_status_checks"], [{"context": "schranken"}])
        self.assertIn(["api", "-X", "POST", "repos/probe/projekt/rulesets", "--input", "-"],
                      [a["args"] for a in self.aufrufe()])

    def test_ohne_pruefllauf_kein_pflicht_check(self):
        code, text = zweigschutz.einrichten(self.p)
        self.assertEqual(code, 0)
        self.assertIn("Pflicht-Check fehlt noch", text)
        self.assertNotIn("required_status_checks", {r["type"] for r in self.gesendet()[0]["rules"]})

    def test_vorhandener_satz_wird_nur_ergaenzt(self):
        os.environ["ZS_FALL"] = "vorhanden"
        schreibe(os.path.join(self.p, ".github", "workflows", "dev-team.yml"), "name: x\n")
        code, text = zweigschutz.einrichten(self.p)
        self.assertEqual(code, 0, text)
        self.assertIn("ergänzt", text)
        satz = self.gesendet()[0]
        typen = {r["type"]: r for r in satz["rules"]}
        self.assertEqual(typen["pull_request"]["parameters"]["required_approving_review_count"], 1)  # nie gelockert
        self.assertIn("required_status_checks", typen)
        self.assertIn("PUT", self.aufrufe()[-1]["args"])

    def test_vollstaendig_nichts_senden(self):
        os.environ["ZS_FALL"] = "vollstaendig"
        schreibe(os.path.join(self.p, ".github", "workflows", "dev-team.yml"), "name: x\n")
        code, text = zweigschutz.einrichten(self.p)
        self.assertEqual(code, 0)
        self.assertIn("schon eingerichtet", text)
        self.assertEqual(self.gesendet(), [])

    def test_privates_repo_gratis_konto_anleitung_statt_fehler(self):
        os.environ["ZS_FALL"] = "gratis"
        code, text = zweigschutz.einrichten(self.p, mit_eintrag=True)
        self.assertEqual(code, 1)
        self.assertIn("GitHub Pro", text)
        self.assertIn("https://github.com/probe/projekt/settings/rules/new?target=branch", text)
        fragen = open(os.path.join(self.p, "docs", "OFFENE_FRAGEN.md"), encoding="utf-8").read()
        nur_simon = fragen.split("## Nur Simon", 1)[1]
        self.assertIn("- [ ] Zweigschutz für `main`", nur_simon)
        self.assertIn("- [ ] Konto anlegen", nur_simon)
        zweigschutz.einrichten(self.p, mit_eintrag=True)   # kein zweiter Eintrag
        self.assertEqual(open(os.path.join(self.p, "docs", "OFFENE_FRAGEN.md"), encoding="utf-8").read().count(
            "Zweigschutz für `main`"), 1)

    def test_fehlende_rechte(self):
        os.environ["ZS_FALL"] = "rechte"
        code, text = zweigschutz.einrichten(self.p)
        self.assertEqual(code, 1)
        self.assertIn("Admin-Rechte", text)

    def test_ohne_gh_und_ohne_github(self):
        nur_git = os.path.join(self.tmp, "nur-git")
        os.makedirs(nur_git)
        os.symlink(shutil.which("git", path=self.alt["PATH"]), os.path.join(nur_git, "git"))
        os.environ["PATH"] = nur_git   # git ja, gh nein
        code, text = zweigschutz.einrichten(self.p)
        self.assertEqual(code, 1)
        self.assertIn("nicht erreichbar", text)
        git(self.p, "remote", "set-url", "origin", "https://example.invalid/x/y.git")
        self.assertEqual(zweigschutz.einrichten(self.p)[0], 2)

    def test_kommandozeile_trocken_sendet_nichts(self):
        r = subprocess.run([sys.executable, os.path.join(SKRIPTE, "zweigschutz.py"), self.p, "--trocken"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("non_fast_forward", r.stdout)
        self.assertEqual(self.aufrufe(), [])


if __name__ == "__main__":
    unittest.main()
