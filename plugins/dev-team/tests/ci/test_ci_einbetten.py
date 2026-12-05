"""Tests für scripts/einbetten.py: Bilder und Stylesheets landen in der Datei, fremde Server sind ein Fehler."""

import os
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))
SKRIPT = os.path.join(PLUGIN, "scripts", "einbetten.py")


class Einbetten(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        Image.new("RGB", (3000, 2000), (120, 90, 60)).save(os.path.join(self.d, "gross.png"))
        open(os.path.join(self.d, "a.css"), "w").write("body{background:url(gross.png)}")

    def lauf(self, html):
        open(os.path.join(self.d, "s.html"), "w").write(html)
        ziel = os.path.join(self.d, "aus.html")
        r = subprocess.run([sys.executable, SKRIPT, os.path.join(self.d, "s.html"), ziel, "--breite", "800"], capture_output=True, text=True)
        return r, open(ziel).read()

    def test_alles_eingebettet(self):
        r, aus = self.lauf('<link rel="stylesheet" href="a.css"><img src="gross.png">')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn('src="gross.png"', aus)
        self.assertEqual(aus.count("data:image/jpeg;base64"), 2)
        self.assertIn("<style>", aus)

    def test_fremder_server_ist_fehler(self):
        r, _ = self.lauf('<img src="https://images.unsplash.com/photo-1">')
        self.assertEqual(r.returncode, 1)
        self.assertIn("fremder Server", r.stdout)


class BlindtestSperre(unittest.TestCase):
    """0.5.0 (Kritik Runde 4): Die Routen-Seite entsteht erst nach dem Blindtest; eine Route mit P0 steht nicht darauf."""

    def setUp(self):
        import json
        self.json = json
        self.d = tempfile.mkdtemp()
        self.arbeit = os.path.join(self.d, "ci", "x", "arbeit")
        self.routen = os.path.join(self.arbeit, "routen")
        for r in ("a", "c"):
            os.makedirs(os.path.join(self.routen, r, "logo"))
            open(os.path.join(self.routen, r, "logo", "logo-zeichen.svg"), "w").write(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10"/></svg>')
        self.bt = os.path.join(self.arbeit, "blindtest")
        os.makedirs(self.bt)
        self.seite = os.path.join(self.routen, "routen-quelle.html")
        self.ziel = os.path.join(self.routen, "routen.html")

    def ergebnis(self, treffer=(), **mehr):
        import time
        e = {"ausstehend": False, "ok": not any(t.get("schwere") == "P0" for t in treffer), "treffer": list(treffer),
             "zeichen": ["zeichen-1"], "zeit": time.time() + 2}
        e.update(mehr)
        self.json.dump(e, open(os.path.join(self.bt, "ergebnis.json"), "w"))

    def lauf(self, html='<img src="a/logo/logo-zeichen.svg"><img src="c/logo/logo-zeichen.svg">'):
        open(self.seite, "w").write(html)
        if os.path.exists(self.ziel):
            os.remove(self.ziel)
        return subprocess.run([sys.executable, SKRIPT, self.seite, self.ziel], capture_output=True, text=True)

    def test_regelversion_abweichend_warnt(self):
        """0.5.1 (Kritik Runde 5): Ergebnis mit alter Regelversion wird nicht still übernommen."""
        sys.path.insert(0, os.path.dirname(SKRIPT))
        import importlib
        bt = importlib.import_module("blindtest")
        self.ergebnis(regelversion="alt0000000000000")
        r = self.lauf()
        self.assertIn("WARNUNG: Blindtest-Regelversion alt0000000000000", r.stdout)
        self.assertIn("Neu-Auswertung nötig", r.stdout)
        self.ergebnis(regelversion=bt.regelversion())
        r = self.lauf()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("Regelversion", r.stdout)
        self.ergebnis()                                    # altes Ergebnis ohne Regelversion
        self.assertIn("Regelversion fehlt", self.lauf().stdout)

    def test_ohne_blindtest_keine_seite(self):
        r = self.lauf()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Blindtest fehlt", r.stdout)
        self.assertFalse(os.path.exists(self.ziel))
        self.ergebnis(ausstehend=True)
        self.assertIn("ausstehend", self.lauf().stdout)

    def test_aelter_als_logos(self):
        self.ergebnis(zeit=1)
        r = self.lauf()
        self.assertEqual(r.returncode, 1)
        self.assertIn("älter als die Logos", r.stdout)

    def test_p0_route_auf_der_seite(self):
        self.ergebnis([{"zeichen": "zeichen-2", "route": "c", "wort": "pfeil", "regel": "Pfeil, Play", "schwere": "P0"}])
        r = self.lauf()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Route c", r.stdout)
        r = self.lauf('<img src="a/logo/logo-zeichen.svg">')          # C von der Seite genommen
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(os.path.exists(self.ziel))

    def test_p1_braucht_antwort_in_routen_md(self):
        self.ergebnis([{"zeichen": "zeichen-1", "route": "a", "wort": "hufeisen", "regel": "Hufeisen", "schwere": "P1"}])
        r = self.lauf()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Blindtest P1: hufeisen", r.stdout)
        open(os.path.join(self.arbeit, "routen.md"), "w").write("## Route A\n- Blindtest P1: Hufeisen – Sockel entfernt, neu getestet\n")
        self.assertEqual(self.lauf().returncode, 0)

    def test_unvollstaendig_und_ausschalter(self):
        self.ergebnis(fehler="keine Antwort zu wort-1")
        self.assertIn("unvollständig", self.lauf().stdout)
        open(self.seite, "w").write("<p>x</p>")
        r = subprocess.run([sys.executable, SKRIPT, self.seite, self.ziel, "--ohne-blindtest"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("ausgeschaltet", r.stdout)


if __name__ == "__main__":
    unittest.main()
