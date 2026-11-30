"""Eichung von scripts/logo_pruefen.py: alle guten Beispiel-Zeichen ohne P0, jedes schlechte mit dem erwarteten P0."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import logo_pruefen as lp  # noqa: E402

BSP = os.path.join(os.path.dirname(__file__), "beispiele")
ERWARTET = {  # schlechtes Beispiel → Regel, die es fangen muss
    "s1-haarlinie-zeichen.svg": "P1",
    "s2-tagline-zeichen.svg": "P1",
    "s3-nur-farbe-zeichen.svg": "P2",
    "s4-verlauf-zeichen.svg": "P4",
    "s5-raster-zeichen.svg": "P4",
    "s6-text-wort.svg": "P4",
    "s7-weiss-zeichen.svg": "P2",
}


def p0(ergebnis):
    return [b for b in ergebnis["befunde"] if b["schwere"] == "P0"]


class Eichung(unittest.TestCase):
    def test_gute_ohne_p0(self):
        for n in sorted(os.listdir(os.path.join(BSP, "gut"))):
            e, _ = lp.pruefe_datei(os.path.join(BSP, "gut", n))
            self.assertEqual(p0(e), [], n)
            self.assertGreaterEqual(e["werte"]["flaechenerhalt"], 0.85, n)

    def test_schlechte_gefangen(self):
        namen = sorted(os.listdir(os.path.join(BSP, "schlecht")))
        self.assertEqual(set(namen), set(ERWARTET))
        for n in namen:
            e, _ = lp.pruefe_datei(os.path.join(BSP, "schlecht", n))
            regeln = {b["regel"] for b in p0(e)}
            self.assertIn(ERWARTET[n], regeln, "%s: %s" % (n, e["befunde"]))

    def test_haarlinie_trennt_deutlich(self):
        gut, _ = lp.pruefe_datei(os.path.join(BSP, "gut", "g5-strich-zeichen.svg"))
        schlecht, _ = lp.pruefe_datei(os.path.join(BSP, "schlecht", "s1-haarlinie-zeichen.svg"))
        self.assertGreater(gut["werte"]["flaechenerhalt"] - schlecht["werte"]["flaechenerhalt"], 0.5)

    def test_einfarbige_weisse_fassung_erlaubt(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "logo-zeichen-weiss.svg")
        open(p, "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path fill="#ffffff" d="M10 10h80v80H10z"/></svg>')
        e, _ = lp.pruefe_datei(p)
        self.assertEqual(p0(e), [])

    def test_klischee_nur_im_eigenen_routen_abschnitt(self):
        besch = ("Standard: Kreuz, Schutzschild.\n## Route A – Kartei\n- Idee: Karteikarten mit Reitern\n"
                 "## Route C – Schild\n- Idee: Symbol Schild an der Tür\n")
        self.assertEqual(lp.pruefe_klischee("ci/x/arbeit/routen/a/logo/logo-zeichen.svg", "", besch), [])
        self.assertTrue(lp.pruefe_klischee("ci/x/arbeit/routen/c/logo/logo-zeichen.svg", "", besch))

    def test_klischee_braucht_begruendung(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "zahnrad-zeichen.svg")
        shutil.copy(os.path.join(BSP, "gut", "g2-ring-zeichen.svg"), p)
        e, _ = lp.pruefe_datei(p)
        k = [b for b in e["befunde"] if b["regel"] == "P8"]
        self.assertTrue(k and not k[0]["begruendet"])
        e, _ = lp.pruefe_datei(p, beschreibung="Klischee: Zahnrad – Wendung: Zähne sind die Zinken der Hobelbank.")
        self.assertTrue([b for b in e["befunde"] if b["regel"] == "P8"][0]["begruendet"])
        e, _ = lp.pruefe_datei(os.path.join(BSP, "gut", "g1-schwalbe-zeichen.svg"), beschreibung="Anwendung: Ladenschild am Haus")
        self.assertEqual([b for b in e["befunde"] if b["regel"] == "P8"], [])

    def test_bericht_und_pruefbild_im_auftrag(self):
        d = tempfile.mkdtemp()
        logo = os.path.join(d, "ci", "x", "arbeit", "routen", "a", "logo")
        os.makedirs(logo)
        shutil.copy(os.path.join(BSP, "gut", "g1-schwalbe-zeichen.svg"), os.path.join(logo, "logo-zeichen.svg"))
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "logo_pruefen.py"), logo], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pruefung = os.path.join(d, "ci", "x", "arbeit", "pruefung")
        namen = os.listdir(pruefung)
        j = [n for n in namen if n.endswith(".json")][0]
        self.assertTrue(json.load(open(os.path.join(pruefung, j)))["ok"])
        self.assertTrue(any(n.endswith(".png") for n in namen))

    def test_paket_meldet_luecken(self):
        d = tempfile.mkdtemp()
        marke = os.path.join(d, "ci", "x", "marke")
        os.makedirs(os.path.join(marke, "schrift"))
        open(os.path.join(marke, "schrift", "Haus.ttf"), "wb").write(b"\0")
        erg = lp.pruefe_paket(marke)
        self.assertFalse(erg["ok"])
        self.assertIn("brandbook.pdf", erg["fehlt"])
        self.assertTrue(any("OFL" in f for f in erg["fehlt"]))
        self.assertTrue(any("logo-zeichen-weiss.svg" in f for f in erg["fehlt"]))


if __name__ == "__main__":
    unittest.main()
