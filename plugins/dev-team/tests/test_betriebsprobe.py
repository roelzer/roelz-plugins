"""Betriebsprobe (3.57.0): Schranke und Ziel-Prüfung blockieren Betriebs-Apps ohne gültige Probe. Ohne KI.

    python3 -m pytest -q plugins/dev-team/tests/test_betriebsprobe.py
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))

from schranke import betriebsprobe as bp  # noqa: E402
from schranke.grundlagen import Ergebnis  # noqa: E402
from schranke.freigabe import Freigabe  # noqa: E402
from schranke.teamkonfig import nur_verschaerft  # noqa: E402

TESTS_SKRIPT = os.path.join(PLUGIN, "scripts", "pruefe-tests.sh")
CLI = os.path.join(PLUGIN, "scripts", "betriebsprobe.py")

ALLE_GRUEN = [("Installation nach installation.md", "✅"), ("Beispieldaten anlegen", "✅"),
              ("Sichern (Backup)", "✅"), ("Löschen", "✅"), ("Wiederherstellen", "✅"),
              ("Update von Vorversion", "entfällt – erste Auslieferung")]


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args], cwd=cwd,
                          check=True, capture_output=True, text=True).stdout.strip()


class Grund(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="probe-")
        self.p = os.path.join(self.tmp, "app")
        os.makedirs(self.p)
        self.schreibe("src/app.py", "def start():\n    return 1\n")
        self.schreibe("tests/test_app.py", "import unittest\nfrom src.app import start\n"
                      "class T(unittest.TestCase):\n    def test_start(self):\n        self.assertEqual(start(), 1)\n")
        self.schreibe("src/__init__.py", "")
        self.schreibe("tests/__init__.py", "")
        self.schreibe(".gitignore", ".dev-team/\n__pycache__/\n")
        self.konfig({"betrieb": True, "testbefehl": "%s -m unittest discover -s tests -t . -v" % sys.executable,
                     "testzahl_muster": r"Ran (\d+) tests?"})
        self.schreibe("docs/uebergabe/installation.md", "# Installation\n1. python3 -m src.app\n")
        git(self.p, "init", "-q")
        self.commit("start")
        self.basis = git(self.p, "rev-parse", "HEAD")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def schreibe(self, rel, inhalt):
        pfad = os.path.join(self.p, rel)
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(inhalt)

    def konfig(self, d):
        self.schreibe(".claude/dev-team.json", json.dumps(d))

    def commit(self, text):
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", text)

    def probe(self, schritte=ALLE_GRUEN, stand=None, datum=None):
        stand = stand or git(self.p, "rev-parse", "--short", "HEAD")
        datum = datum or (datetime.now() + timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M")
        zeilen = "\n".join("| %s | %s | Beleg |" % s for s in schritte)
        self.schreibe(bp.DATEI, "# Betriebsprobe\n\nProbe-Datum: %s\nStand: %s\n\n| Schritt | Ergebnis | Beleg |\n"
                      "|---|---|---|\n%s\n" % (datum, stand, zeilen))

    def pruefe(self, freigabe=None, auslieferung=True):
        e = Ergebnis()
        konfig = json.load(open(os.path.join(self.p, ".claude", "dev-team.json")))
        bp.betriebsprobe_pruefen(e, self.p, konfig, freigabe or Freigabe(), auslieferung)
        return e


class TestErkennung(Grund):
    def test_betrieb_true(self):
        self.assertTrue(bp.ist_betriebs_app(self.p, {"betrieb": True})[0])

    def test_installationsanleitung_ohne_schluessel(self):
        self.assertTrue(bp.ist_betriebs_app(self.p, {})[0])

    def test_eigengebrauch_ausgenommen(self):
        self.assertFalse(bp.ist_betriebs_app(self.p, {"betrieb": False})[0])
        self.konfig({"betrieb": False})
        e = self.pruefe()
        self.assertEqual((e.fehler, e.warnungen, e.ok), ([], [], []))

    def test_werkzeug_ohne_anleitung_nicht_betroffen(self):
        os.remove(os.path.join(self.p, bp.ANLEITUNG))
        self.assertFalse(bp.ist_betriebs_app(self.p, {})[0])

    def test_eigengebrauch_nur_mit_freigabe(self):
        # true darf der Projektleiter selbst setzen, false (Ausnahme) braucht Simons Freigabe
        self.assertTrue(nur_verschaerft('{"testbefehl": "t"}', '{"testbefehl": "t", "betrieb": true}'))
        self.assertFalse(nur_verschaerft('{"testbefehl": "t"}', '{"testbefehl": "t", "betrieb": false}'))
        self.assertFalse(nur_verschaerft('{"betrieb": true}', '{"betrieb": false}'))


class TestProbe(Grund):
    def test_fehlt_blockiert(self):
        e = self.pruefe()
        self.assertTrue(any("BETRIEBSPROBE.md fehlt" in f for f in e.fehler), e.fehler)
        self.assertIn("betriebsprobe.md", e.fehler[0])

    def test_gueltig(self):
        self.probe()
        self.commit("probe")
        e = self.pruefe()
        self.assertEqual(e.fehler, [])
        self.assertTrue(e.ok)

    def test_code_nach_probe_blockiert(self):
        self.probe()
        self.commit("probe")
        self.schreibe("src/app.py", "def start():\n    return 2\n")
        self.commit("fix")
        e = self.pruefe()
        self.assertTrue(any("Code seit der Probe" in f for f in e.fehler), e.fehler)

    def test_doku_und_tests_nach_probe_erlaubt(self):
        self.probe()
        self.commit("probe")
        self.schreibe("docs/uebergabe/installation.md", "# Installation\n1. genauer\n")
        self.schreibe("README.md", "# App\n")
        self.schreibe("tests/test_mehr.py", "import unittest\n")
        self.commit("doku")
        self.assertEqual(self.pruefe().fehler, [])

    def test_schritt_rot_blockiert(self):
        schritte = list(ALLE_GRUEN)
        schritte[4] = ("Wiederherstellen", "❌ Daten fehlen")
        self.probe(schritte)
        e = self.pruefe()
        self.assertTrue(any("„Wiederherstellen“ ist rot" in f for f in e.fehler), e.fehler)

    def test_schritt_fehlt_oder_offen(self):
        self.probe(ALLE_GRUEN[:3] + [("Löschen", "❔")])
        fehler = " ".join(self.pruefe().fehler)
        self.assertIn("„Löschen“ ohne Ergebnis", fehler)
        self.assertIn("„Wiederherstellen“ fehlt", fehler)

    def test_datum_aelter_als_letzter_code_commit(self):
        self.probe(datum="2020-01-01 10:00")
        e = self.pruefe()
        self.assertTrue(any("älter als der letzte Code-Commit" in f for f in e.fehler), e.fehler)

    def test_ohne_datum_und_stand(self):
        self.schreibe(bp.DATEI, "# Betriebsprobe\nalles gut\n")
        fehler = " ".join(self.pruefe().fehler)
        self.assertIn("kein Probe-Datum", fehler)
        self.assertIn("kein Stand", fehler)

    def test_fremder_stand(self):
        self.probe(stand="deadbeef12")
        self.assertTrue(any("kein bekannter Commit" in f for f in self.pruefe().fehler))

    def test_update_entfaellt_nicht_bei_vorversion(self):
        git(self.p, "tag", "v1.0.0")
        self.probe()
        e = self.pruefe()
        self.assertTrue(any("Vorversion" in f for f in e.fehler), e.fehler)
        schritte = ALLE_GRUEN[:5] + [("Update von v1.0.0", "✅ Daten erhalten")]
        self.probe(schritte)
        self.assertEqual(self.pruefe().fehler, [])

    def test_ohne_anleitung_nur_warnung(self):
        os.remove(os.path.join(self.p, bp.ANLEITUNG))
        e = self.pruefe()
        self.assertEqual(e.fehler, [])
        self.assertTrue(any("noch keine Installationsanleitung" in w for w in e.warnungen))

    def test_meilenstein_nur_warnung(self):
        e = self.pruefe(auslieferung=False)
        self.assertEqual(e.fehler, [])
        self.assertTrue(any("Meilenstein: nur Hinweis" in w for w in e.warnungen), e.warnungen)

    def test_freigabe_macht_warnung(self):
        e = self.pruefe(Freigabe("Simon: ohne Probe ausliefern", ["betriebsprobe"]))
        self.assertEqual(e.fehler, [])
        self.assertTrue(any("Freigabe" in w for w in e.warnungen))


class TestEinbindung(Grund):
    def schranke(self, *extra):
        return subprocess.run(["bash", TESTS_SKRIPT, "--basis", self.basis, "--rolle", "projektleiter", *extra],
                              cwd=self.p, capture_output=True, text=True)

    def test_schranke_meilenstein_gruen_mit_hinweis(self):
        r = self.schranke()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("WARNUNG: Betriebs-App", r.stdout)

    def test_schranke_auslieferung_rot_dann_gruen(self):
        r = self.schranke("--auslieferung")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("FEHLER:  Betriebs-App", r.stdout)
        self.probe()
        self.commit("probe")
        r = self.schranke("--auslieferung")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Betriebsprobe gültig", r.stdout)

    def test_entwickler_rolle_unberuehrt(self):
        r = subprocess.run(["bash", TESTS_SKRIPT, "--basis", self.basis, "--rolle", "tester", "--ohne-lauf"],
                           cwd=self.p, capture_output=True, text=True)
        self.assertNotIn("Betriebsprobe", r.stdout)

    def test_ziel_pruefung(self):
        import ziel_pruefen
        offen = " ".join(ziel_pruefen.offene_punkte(self.p))
        self.assertIn("ohne gültige Betriebsprobe", offen)
        self.probe()
        self.commit("probe")
        self.assertNotIn("Betriebsprobe", " ".join(ziel_pruefen.offene_punkte(self.p)))

    def test_cli_vorlage_ist_noch_nicht_gueltig(self):
        r = subprocess.run([sys.executable, CLI, "vorlage", self.p], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        text = open(os.path.join(self.p, bp.DATEI), encoding="utf-8").read()
        self.assertIn(git(self.p, "rev-parse", "--short=12", "HEAD"), text)
        r = subprocess.run([sys.executable, CLI, "pruefen", self.p], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ohne Ergebnis", r.stdout)
        text = text.replace("| ❔ |", "| ✅ |").replace("| Update von Vorversion | ✅ |",
                                                       "| Update von Vorversion | entfällt – erste Auslieferung |")
        self.schreibe(bp.DATEI, text)
        r = subprocess.run([sys.executable, CLI, "pruefen", self.p], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
