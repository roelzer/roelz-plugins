"""Tests für die Aufteilung der beiden großen Prüfskripte in Pakete (seit 3.48.1):
scripts/schranke/ (Test-Schranke, Einstieg pruefe_tests.py) und scripts/angriff/ (Scope-Sperre, Einstieg
angriff_scope.py). Geprüft wird, dass die Einstiege alles wie bisher anbieten, jedes Modul für sich ladbar und
klein bleibt, und je Modul eine kleine Kernprüfung.

Ausführen:
    python3 -m unittest discover -s plugins/dev-team/tests -v
"""

import importlib
import importlib.util
import os
import subprocess
import sys
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPTE = os.path.join(PLUGIN, "scripts")
sys.path.insert(0, SKRIPTE)

import angriff_scope  # noqa: E402
import pruefe_tests  # noqa: E402

PAKETE = {
    "schranke": ("pruefe_tests", ["grundlagen", "testinhalt", "freigabe", "teamkonfig", "diff", "abnahme",
                                  "teamplan", "sicherheit", "testlauf", "betriebsprobe", "befunde"]),
    "angriff": ("angriff_scope", ["listen", "rechner", "scope", "zerlegen", "ziele", "werkzeugpruefung",
                                  "analyse", "hook", "funde"]),
}
GROESSTE_DATEI = 16 * 1024   # Bytes; Anlass der Aufteilung waren Prüfdateien mit 56 und 61 KB


class Aufteilung(unittest.TestCase):
    def test_einstieg_bietet_alle_namen_der_module(self):
        for paket, (einstieg, module) in PAKETE.items():
            e = importlib.import_module(einstieg)
            for name in module:
                m = importlib.import_module("%s.%s" % (paket, name))
                eigene = [n for n, w in vars(m).items() if not n.startswith("__") and n != "_n"  # _n: Schleifenvariable
                          and getattr(w, "__module__", m.__name__) == m.__name__ and not isinstance(w, type(os))]
                self.assertTrue(eigene, "%s.%s definiert nichts" % (paket, name))
                for n in eigene:
                    self.assertIs(getattr(e, n, None), getattr(m, n), "%s.%s fehlt im Einstieg %s" % (name, n, einstieg))

    def test_jedes_modul_hat_beschreibung_und_bleibt_klein(self):
        for paket, (einstieg, module) in PAKETE.items():
            for name in module + ["__init__"]:
                pfad = os.path.join(SKRIPTE, paket, name + ".py")
                self.assertLessEqual(os.path.getsize(pfad), GROESSTE_DATEI, pfad)
                m = importlib.import_module(paket if name == "__init__" else "%s.%s" % (paket, name))
                self.assertTrue((m.__doc__ or "").strip(), "%s ohne Beschreibung" % pfad)
                if name != "__init__":
                    self.assertIn(name, importlib.import_module(paket).__doc__, "%s fehlt in der Übersicht" % name)
            self.assertLessEqual(os.path.getsize(os.path.join(SKRIPTE, einstieg + ".py")), GROESSTE_DATEI)

    def test_kein_modul_vergessen(self):
        for paket, (_, module) in PAKETE.items():
            da = sorted(d[:-3] for d in os.listdir(os.path.join(SKRIPTE, paket))
                        if d.endswith(".py") and d != "__init__.py")
            self.assertEqual(da, sorted(module), paket)

    def test_einstieg_ladbar_ohne_skriptordner_im_suchpfad(self):
        # abnahme_pruefsummen.py/geschuetzt_schreiben.py und Tests laden die Einstiege auch über ihren Dateipfad.
        code = ("import importlib.util, sys\n"
                "sys.path = [p for p in sys.path if 'scripts' not in p]\n"
                "for n in ('pruefe_tests', 'angriff_scope'):\n"
                "    s = importlib.util.spec_from_file_location(n, %r + '/' + n + '.py')\n"
                "    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
                "print('ok')\n" % SKRIPTE)
        r = subprocess.run([sys.executable, "-c", code], cwd="/", capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "ok", r.stderr)

    def test_schranke_findet_skriptordner(self):
        # HIER/PLUGIN zeigen weiter auf scripts/ bzw. den Plugin-Ordner (pruefe_sicherheit.py, team.json).
        self.assertEqual(pruefe_tests.HIER, SKRIPTE)
        self.assertEqual(pruefe_tests.PLUGIN, PLUGIN)
        self.assertTrue(pruefe_tests.lade_team())


class SchrankeModule(unittest.TestCase):
    def test_testinhalt(self):
        from schranke import testinhalt
        self.assertTrue(testinhalt.leere_python_tests("def test_a():\n    assert True\n"))
        self.assertFalse(testinhalt.leere_python_tests("def test_a():\n    assert f() == 1\n"))
        self.assertTrue(testinhalt.testwerkzeug_eingriffe("import unittest\nunittest.TestCase.assertEqual = None\n"))

    def test_freigabe(self):
        from schranke.freigabe import Freigabe
        fg = Freigabe("x | y | tests/referenz/a/ | Grund", ["tests/referenz/a/"])
        self.assertTrue(fg.deckt("tests/referenz/a/fall.json"))
        self.assertFalse(fg.deckt("tests/referenz/b/fall.json"))
        self.assertFalse(Freigabe().deckt("egal"))

    def test_teamkonfig(self):
        from schranke.teamkonfig import nur_verschaerft
        self.assertTrue(nur_verschaerft('{"zusatzbefehle": ["a"]}', '{"zusatzbefehle": ["a", "b"]}'))
        self.assertFalse(nur_verschaerft('{"testbefehl": "a"}', '{"testbefehl": "b"}'))

    def test_diff(self):
        from schranke.diff import ist_testdatei
        self.assertTrue(ist_testdatei("tests"))
        self.assertFalse(ist_testdatei("code"))

    def test_teamplan(self):
        from schranke.teamplan import RISIKO_MUSTER
        self.assertTrue(RISIKO_MUSTER.search("passwort = eingabe()"))
        self.assertFalse(RISIKO_MUSTER.search("summe = a + b"))

    def test_testlauf(self):
        from schranke.testlauf import letzter_lauf_pfad
        self.assertTrue(letzter_lauf_pfad("/p").replace("\\", "/").endswith(".dev-team/letzter-gruener-lauf.json"))


class AngriffModule(unittest.TestCase):
    def test_rechner(self):
        from angriff.rechner import art
        self.assertEqual(art("localhost"), "loopback")
        self.assertEqual(art("169.254.169.254"), "metadaten")
        self.assertEqual(art("example.com"), "oeffentlich")

    def test_zerlegen(self):
        from angriff.zerlegen import segmente
        self.assertEqual([s[0][0] for s in segmente("curl http://localhost:3000 && echo hi")], ["curl", "echo"])

    def test_ziele(self):
        from angriff.ziele import ziele_aus_text
        self.assertTrue(ziele_aus_text("siehe http://127.0.0.1:3000/x"))

    def test_funde(self):
        from angriff.funde import funde_fehler
        self.assertTrue(funde_fehler("kein Objekt"))

    def test_gesperrt_ist_dieselbe_klasse(self):
        from angriff.listen import Gesperrt
        self.assertIs(angriff_scope.Gesperrt, Gesperrt)


if __name__ == "__main__":
    unittest.main()
