"""bildfolge.py (3.81): gerenderte Kamerafahrt packen – WebP ohne Metadaten, Handy hochkant, Standbild, Budget."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SKRIPT = os.path.join(os.path.dirname(__file__), "..", "..", "fach", "website", "scripts", "bildfolge.py")
JS = os.path.join(os.path.dirname(__file__), "..", "..", "fach", "website", "bibliothek", "_kern", "bildfolge.js")


def lauf(*args):
    return subprocess.run([sys.executable, SKRIPT] + list(args), capture_output=True, text=True)


def bilder(ordner, n=6, groesse=(1080, 1080)):
    os.makedirs(ordner, exist_ok=True)
    for i in range(n):
        img = Image.new("RGB", groesse, (20 * i, 80, 160))
        exif = Image.Exif(); exif[0x010F] = "Kamera mit Seriennummer"
        img.save(os.path.join(ordner, "f%03d.png" % i), exif=exif)


class Bildfolge(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.roh = os.path.join(self.d, "render")
        self.ziel = os.path.join(self.d, "site", "fahrt")

    def test_packen_mit_handy_aus_mitte(self):
        bilder(self.roh)
        r = lauf("packen", self.roh, "--ziel", self.ziel, "--handy-aus-mitte")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        info = json.load(open(os.path.join(self.ziel, "fahrt.json")))
        self.assertEqual(info["bilder"], 6)
        self.assertEqual((info["breite"], info["hoehe"]), (1080, 1080))
        self.assertLess(info["handy_breite"] / info["handy_hoehe"], 0.6)   # hochkant 9:16
        for i in range(1, 7):
            self.assertTrue(os.path.exists(os.path.join(self.ziel, "d", "%04d.webp" % i)))
            self.assertTrue(os.path.exists(os.path.join(self.ziel, "h", "%04d.webp" % i)))
        self.assertTrue(os.path.exists(os.path.join(self.ziel, "poster.jpg")))
        with Image.open(os.path.join(self.ziel, "d", "0001.webp")) as w:
            self.assertFalse(w.getexif())   # keine Metadaten in der Lieferung
        self.assertEqual(lauf("pruefen", os.path.join(self.d, "site")).returncode, 0)

    def test_budget_ueberschritten_bricht_ab(self):
        bilder(self.roh)
        r = lauf("packen", self.roh, "--ziel", self.ziel, "--budget-mb", "0.00001")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Budget", r.stdout)

    def test_handy_folge_muss_gleich_lang_sein(self):
        bilder(self.roh, 6); bilder(os.path.join(self.d, "hoch"), 4, (450, 800))
        r = lauf("packen", self.roh, "--ziel", self.ziel, "--handy", os.path.join(self.d, "hoch"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("gleich lang", r.stderr)

    def test_pruefen_meldet_fehlendes_bild_und_fehlende_handy_folge(self):
        bilder(self.roh)
        lauf("packen", self.roh, "--ziel", self.ziel)
        os.remove(os.path.join(self.ziel, "d", "0003.webp"))
        r = lauf("pruefen", os.path.join(self.d, "site"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("desktop-Bild 3 fehlt", r.stdout)
        self.assertIn("keine Handy-Folge", r.stdout)

    def test_zu_kleine_bilder_sind_fehler(self):
        # Messung 13.12.2026: 960×540 gerendert, Handy aus der Mitte nur 304 px breit – Kritiker: „zu klein“
        bilder(self.roh, 4, (960, 540))
        r = lauf("packen", self.roh, "--ziel", self.ziel, "--handy-aus-mitte")
        self.assertEqual(r.returncode, 1)
        self.assertIn("mindestens 1080 px", r.stdout)
        self.assertIn("mindestens 540 px", r.stdout)

    def test_pruefen_meldet_kaputte_fahrt(self):
        os.makedirs(self.ziel)
        open(os.path.join(self.ziel, "fahrt.json"), "w").write("{}")
        r = lauf("pruefen", os.path.join(self.d, "site"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("unvollständig", r.stdout)

    def test_abspieler_syntax(self):
        self.assertEqual(subprocess.run(["node", "--check", JS]).returncode, 0)


if __name__ == "__main__":
    unittest.main()
