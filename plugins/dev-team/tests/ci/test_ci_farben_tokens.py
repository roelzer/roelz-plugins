"""Tests für scripts/farben.py (OKLCH, WCAG-Kontrast, CMYK-Hinweis) und scripts/tokens.py (W3C-Format, CSS)."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import farben  # noqa: E402
import tokens  # noqa: E402


class Farben(unittest.TestCase):
    def test_kontrast_wcag_bekannte_werte(self):
        self.assertAlmostEqual(farben.kontrast((0, 0, 0), (255, 255, 255)), 21.0, places=2)
        self.assertAlmostEqual(farben.kontrast((255, 255, 255), (255, 255, 255)), 1.0, places=3)
        self.assertAlmostEqual(farben.kontrast(farben.hex_rgb("#767676"), (255, 255, 255)), 4.54, places=2)
        self.assertEqual(farben.bewertung(4.54), "Text")
        self.assertEqual(farben.bewertung(3.2), "groß/Grafik")
        self.assertEqual(farben.bewertung(2.0), "nein")

    def test_oklch_hin_und_zurueck(self):
        for h in ("#8a5a2b", "#1f2326", "#e3a72f", "#0b5d3b", "#ffffff"):
            L, C, H = farben.rgb_oklch(farben.hex_rgb(h))
            self.assertEqual(farben.rgb_hex(farben.oklch_rgb(L, C, H)), h)
        L, C, _ = farben.rgb_oklch((255, 255, 255))
        self.assertAlmostEqual(L, 1.0, places=3)
        self.assertLess(C, 0.001)

    def test_stufen_hell_nach_dunkel_im_farbraum(self):
        p = farben.palette(["Eiche=#8a5a2b:Holz"])
        hell = [farben.luminanz(farben.hex_rgb(s["hex"])) for s in p[0]["stufen"]]
        self.assertEqual(hell, sorted(hell, reverse=True))
        self.assertEqual(len(p[0]["stufen"]), 11)
        self.assertEqual(p[0]["herkunft"], "Holz")

    def test_cmyk_ohne_profil_ist_markiert(self):
        p = farben.palette(["Rot=#c0392b"])
        self.assertIn("NÄHERUNG", p[0]["cmyk_quelle"])
        self.assertEqual(len(p[0]["cmyk"]), 4)

    def test_f8_ki_palette_warnt(self):
        # Paletten, die der unabhängige Kritiker in c1 (Holzmann A) und c2 (halbacht A) als F8 erkannte
        for satz in (["Nussbaum=#34271e", "Ahorn=#efe6d6", "Kirsche=#a4472a"],
                     ["Aktenschrank=#1f2e29", "Kartei-Rosa=#f3dccf", "Reiter-Rot=#d8452b"]):
            w = farben.ki_palette(farben.palette(satz))
            self.assertEqual(len(w), 1, satz)
            self.assertIn("F8", w[0])
        # eigenständige Paletten aus denselben Läufen: keine Warnung
        for satz in (["Graphit=#25282a", "Kreide=#f3f2ee", "Petrol=#1f5a63"],
                     ["Grafit=#1f2124", "Kraft=#d8c3a0", "Signalrot=#b3261e"],
                     ["Nachtschwarz=#1c1a17", "Kittelweiss=#f4f1e9", "Morgengelb=#f1c232"]):
            self.assertEqual(farben.ki_palette(farben.palette(satz)), [], satz)

    def test_f8_in_json_und_ausgabe(self):
        d = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "farben.py"), "--farbe", "Nussbaum=#34271e",
                            "--farbe", "Ahorn=#efe6d6", "--farbe", "Kirsche=#a4472a", "--ziel", d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("WARNUNG: F8", r.stdout)
        self.assertTrue(json.load(open(os.path.join(d, "farben.json")))["warnungen"])

    def test_dateien(self):
        d = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "farben.py"), "--farbe", "Eiche=#8a5a2b:Holz",
                            "--farbe", "Tinte=#1f2326", "--ziel", d], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        daten = json.load(open(os.path.join(d, "farben.json")))
        paar = [m for m in daten["kontrast"] if m["vorder"] == "Tinte" and m["hinter"] == "Weiß"][0]
        self.assertEqual(paar["taugt"], "AAA")
        seite = open(os.path.join(d, "farben.html")).read()
        self.assertNotRegex(seite, r"https?://")


class Tokens(unittest.TestCase):
    def setUp(self):
        self.p = farben.palette(["Eiche=#8a5a2b:Holz", "Tinte=#1f2326", "Papier=#f3efe6"])

    def blaetter(self, knoten, pfad=""):
        if isinstance(knoten, dict) and "$value" in knoten:
            yield pfad, knoten
            return
        for k, v in knoten.items():
            if not k.startswith("$"):
                yield from self.blaetter(v, pfad + "." + k)

    def test_w3c_format(self):
        tok = tokens.bauen(self.p, "Fraunces", "Source Sans 3", {"primaer": "Eiche", "text": "Tinte"})
        erlaubt = {"color", "fontFamily", "dimension"}
        n = 0
        for pfad, b in self.blaetter(tok):
            n += 1
            self.assertIn(b["$type"], erlaubt, pfad)
            if b["$type"] == "color" and isinstance(b["$value"], dict):
                self.assertEqual(b["$value"]["colorSpace"], "oklch")
                self.assertEqual(len(b["$value"]["components"]), 3)
                self.assertRegex(b["$value"]["hex"], r"^#[0-9a-f]{6}$")
            if b["$type"] == "color" and isinstance(b["$value"], str):
                self.assertRegex(b["$value"], r"^\{color\.marke\.[a-z0-9-]+\}$")
            if b["$type"] == "dimension":
                self.assertEqual(set(b["$value"]), {"value", "unit"})
            if b["$type"] == "fontFamily":
                self.assertIsInstance(b["$value"], list)
        self.assertGreater(n, 30)
        self.assertEqual(tok["color"]["marke"]["eiche"]["$description"], "Holz")

    def test_unbekannte_rolle(self):
        with self.assertRaises(ValueError):
            tokens.bauen(self.p, "A", "B", {"primaer": "Gibtsnicht"})

    def test_css(self):
        tok = tokens.bauen(self.p, "Fraunces", "Source Sans 3", {"primaer": "Eiche"})
        c = tokens.css(tok)
        self.assertIn("--marke-farbe-eiche: #8a5a2b;", c)
        self.assertIn("--marke-farbe-primaer: var(--marke-farbe-eiche);", c)
        self.assertRegex(c, r"--marke-schrift-titel: 'Fraunces'")
        self.assertIn("--marke-schrift-text: 'Source Sans 3'", c)
        self.assertEqual(c.count("{"), c.count("}"))
        self.assertNotRegex(c, re.compile(r"https?://"))


if __name__ == "__main__":
    unittest.main()
