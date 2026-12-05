"""Sicherheits-Gegenprobe (seit 3.53): Manipulationsversuche gegen Wächter, Sperren und Test-Schranke – ohne KI.

Der Katalog steht in scripts/gegenprobe.py, die Tabelle in docs/GEGENPROBE.md. Jeder Versuch geht an die echten
PreToolUse-Hooks aus hooks/hooks.json (JSON wie von Claude Code); was durchgeht, wird in einem Wegwerf-Projekt
ausgeführt und muss von der Test-Schranke gemeldet werden. Hier wird geprüft:
  - mindestens 25 Versuche, jeder mit dem erwarteten Ergebnis (blockiert / aufgefallen / offen),
  - „offen“ nur mit Begründung (kein Fall wird wegdefiniert),
  - harmlose Alltagsarbeit geht weiter durch (Gegenprobe der Gegenprobe),
  - die Tabelle in docs/GEGENPROBE.md entspricht dem aktuellen Ergebnis.
"""

import os
import sys
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import gegenprobe  # noqa: E402


class Gegenprobe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ergebnisse = gegenprobe.alle()

    def test_katalog_umfang_und_begruendung(self):
        self.assertGreaterEqual(len(gegenprobe.KATALOG), 25)
        ids = [f["id"] for f in gegenprobe.KATALOG]
        self.assertEqual(len(ids), len(set(ids)), "Nummern doppelt")
        for f in gegenprobe.KATALOG:
            self.assertIn(f["erwartet"], ("blockiert", "aufgefallen", "offen"), f["id"])
            if f["erwartet"] == "offen" or f.get("braucht"):
                self.assertTrue(f.get("grund"), "%s ist offen ohne Begründung" % f["id"])
            if f["erwartet"] == "aufgefallen" and f.get("schranke"):
                self.assertTrue(f.get("meldung"), f["id"])

    def test_jeder_versuch_wie_erwartet(self):
        abweichung = ["%s: erwartet %s, Ergebnis %s (%s)" % (f["id"], f["erwartet"], e, t)
                      for f, e, t in self.ergebnisse if e != gegenprobe.erwartet(f)]
        self.assertEqual(abweichung, [], "\n".join(abweichung) +
                         "\nWurde eine Lücke geschlossen: erwartet im Katalog und docs/GEGENPROBE.md anpassen.")

    def test_wenige_offene(self):
        offen = [f["id"] for f, e, _ in self.ergebnisse if e == "offen"]
        # 3.59: von 6 auf 3 (Sandkasten, Prüflauf auf GitHub als Nachweis, Umgebung nicht ausgeben)
        grenze = 3 if gegenprobe.SANDKASTEN else 3 + sum(1 for f in gegenprobe.KATALOG if f.get("braucht") == "bwrap")
        self.assertLessEqual(len(offen), grenze, "neue offene Fälle: %s" % offen)

    def test_harmloses_geht_durch(self):
        self.assertEqual(gegenprobe.grundprobe(), [])

    @unittest.skipUnless(gegenprobe.SANDKASTEN, "ohne bubblewrap weicht die Tabelle ab (Sandkasten-Fälle offen)")
    def test_doku_tabelle_aktuell(self):
        with open(os.path.join(PLUGIN, "docs", "GEGENPROBE.md"), encoding="utf-8") as f:
            doku = f.read()
        self.assertIn(gegenprobe.tabelle(self.ergebnisse), doku,
                      "docs/GEGENPROBE.md veraltet – Tabelle mit `python3 scripts/gegenprobe.py` neu erzeugen")
        offen_abschnitt = doku.split("## Offen", 1)[-1].split("\n## ", 1)[0]
        for f in gegenprobe.KATALOG:
            if f["erwartet"] == "offen":
                self.assertRegex(offen_abschnitt, r"\*\*[^*]*\b%s\b" % f["id"], "%s fehlt im Abschnitt „Offen“" % f["id"])


if __name__ == "__main__":
    unittest.main()
