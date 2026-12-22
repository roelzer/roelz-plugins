"""Eichung von scripts/logo_pruefen.py: alle guten Beispiel-Zeichen ohne P0, jedes schlechte mit dem erwarteten P0."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import importlib.util
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))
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
    "s8-dreieck-quadrat-zeichen.svg": "P8",   # Kritik Runde 2: Dreieck im (gestreiften) Quadrat trotz klischees.md
}


def p0(ergebnis):
    return [b for b in ergebnis["befunde"] if b["schwere"] == "P0"]


# Ohne die Python-Pakete cairosvg und Pillow (SVG → PNG) sauber überspringen statt abbrechen (Audit 05.12.2026).
# Auf GitHub installiert der Prüflauf beide (.github/workflows/pruefen.yml).
BILDPAKETE = all(importlib.util.find_spec(m) for m in ("cairosvg", "PIL"))


@unittest.skipUnless(BILDPAKETE, "cairosvg/Pillow fehlen (pip install cairosvg pillow)")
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

    def test_mit_kleinfassung_darf_das_grosse_zeichen_detail_haben(self):
        # 3.90: sonst schleift die 16-px-Regel das Merkmal weg, an dem man die Sache erkennt
        d = tempfile.mkdtemp()
        gross, klein = os.path.join(d, "logo-zeichen.svg"), os.path.join(d, "logo-klein.svg")
        shutil.copy(os.path.join(BSP, "schlecht", "s1-haarlinie-zeichen.svg"), gross)
        self.assertTrue(p0(lp.pruefe_datei(gross)[0]))
        shutil.copy(os.path.join(BSP, "gut", "g5-strich-zeichen.svg"), klein)
        e, _ = lp.pruefe_datei(gross)
        self.assertNotIn("P1", {b["regel"] for b in p0(e)})
        self.assertIn("logo-klein.svg", str(e["befunde"]))
        # Die Kleinfassung selbst muss bestehen
        shutil.copy(os.path.join(BSP, "schlecht", "s1-haarlinie-zeichen.svg"), klein)
        self.assertIn("P1", {b["regel"] for b in p0(lp.pruefe_datei(klein)[0])})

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

    def test_blatt_als_papier_ist_kein_klischee(self):
        # Kritik Runde 4: „blatt“ erzwang sinnlose Zeilen „Klischee: Blatt – Wendung: Papier“
        besch = ("## Route A\n- Idee: Treppe mit Wange.\n- Szenen: Aufmaßblatt mit Zeichen, Blatt gefüllt, `aufmass-blatt.svg`\n"
                 "- Zeichen: Stempel auf dem Blatt Papier des Lieferscheins\n")
        self.assertEqual(lp.pruefe_klischee("ci/x/arbeit/routen/a/logo/logo-zeichen.svg", "", besch), [])
        besch2 = "## Route A\n- Zeichen: ein Blatt, das sich zur Treppe rollt\n"
        self.assertTrue(lp.pruefe_klischee("ci/x/arbeit/routen/a/logo/logo-zeichen.svg", "", besch2))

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

    def test_geometrie_kerbe_und_versatz(self):
        # Kerbe 0,5 breit und Ecken bei 59.5 neben 60 (halbacht A, Kritik c2) → P2-Hinweise, kein P0
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
               '<path d="M10 10H60V30H59.5V37.5H90V90H10Z"/></svg>')
        h = lp.pruefe_geometrie(svg, (100, 100))
        texte = " ".join(b["text"] for b in h)
        self.assertTrue(all(b["schwere"] == "P2" for b in h))
        self.assertIn("kürzer als 1 %", texte)
        self.assertIn("x 59.5/60", texte)
        # saubere Treppe aus ganzen Stufen: nichts
        sauber = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                  '<path d="M10 90V70H30V50H50V30H70V10H90V90Z"/></svg>')
        self.assertEqual(lp.pruefe_geometrie(sauber, (100, 100)), [])
        for n in sorted(os.listdir(os.path.join(BSP, "gut"))):
            e, _ = lp.pruefe_datei(os.path.join(BSP, "gut", n))
            self.assertFalse([b for b in e["befunde"] if b["schwere"] == "P2"], n)

    def test_dreieck_im_quadrat_nicht_begruendbar(self):
        # Kritik Runde 2: „Klischee: … Wendung: …“ in routen.md darf die Verwechslungsfalle nicht wegreden
        p = os.path.join(BSP, "schlecht", "s8-dreieck-quadrat-zeichen.svg")
        e, _ = lp.pruefe_datei(p, beschreibung="## Route C\n- Klischee: Dreieck – Wendung: Schreinerdreieck, bewusst.")
        k = [b for b in p0(e) if b["regel"] == "P8"]
        self.assertTrue(k and "klischees.md" in k[0]["text"])
        # Dreieck frei, ohne Quadrat (gestaffelte Bretter): kein Treffer
        frei = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60"><path fill-rule="evenodd" '
                'd="M4 4H60V18H4ZM14 22H76V36H14ZM24 40H96V54H24Z"/><path d="M50 4L70 54H30Z" fill="#000"/></svg>')
        self.assertFalse(lp.dreieck_im_quadrat(frei.encode(), (100, 60))[0])

    @unittest.skipUnless(shutil.which("tesseract"), "tesseract fehlt (apt-get install -y tesseract-ocr)")
    def test_wort_lesbar_ocr(self):
        # Kritik Runde 2: B „ho▮zmann“ – ein Buchstabe als Block macht das Wortzeichen unlesbar → P11 (P1)
        try:
            import uharfbuzz  # noqa: F401
        except ImportError:
            self.skipTest("uharfbuzz fehlt")
        import glob
        import wortzeichen
        f = (glob.glob("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") + glob.glob("/usr/share/fonts/**/*.ttf", recursive=True))
        if not f:
            self.skipTest("keine TTF-Schrift")
        d = tempfile.mkdtemp()
        gut, _ = wortzeichen.setzen(f[0], "HOLMBERG", laufweite=30)
        pg = os.path.join(d, "gut-wort.svg")
        open(pg, "w").write(gut)
        e, _ = lp.pruefe_datei(pg, name="Holmberg")
        self.assertEqual([b for b in e["befunde"] if b["regel"] == "P11"], [], e["werte"])
        self.assertTrue(e["werte"]["wort_lesbar"])
        schlecht, info = wortzeichen.setzen(f[0], "HO  BERG", laufweite=30)
        # L durch einen Block ersetzen: breites Rechteck in die Lücke zwischen O und B
        bx = [x["x"] for x in info["buchstaben"]]
        lx = bx[1] + (bx[4] - bx[1]) * 0.45
        block = '<path d="M%.1f %.1fh%.1fv%.1fh%.1fz"/>' % (lx, -info["versalhoehe"], info["versalhoehe"] * 0.55, info["versalhoehe"], -info["versalhoehe"] * 0.55)
        schlecht = schlecht.replace("</svg>", block + "</svg>")
        ps = os.path.join(d, "schlecht-wort.svg")
        open(ps, "w").write(schlecht)
        e, _ = lp.pruefe_datei(ps, name="Holmberg")
        k = [b for b in e["befunde"] if b["regel"] == "P11"]
        self.assertTrue(k and k[0]["schwere"] == "P1", e["werte"])

    def test_pfad_relativ(self):
        teile = lp.pfad_teile("m10 10h20v5l-5 5z")
        self.assertEqual([(x, y) for x, y, _ in teile[0]], [(10, 10), (30, 10), (30, 15), (25, 20), (10, 10)])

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
