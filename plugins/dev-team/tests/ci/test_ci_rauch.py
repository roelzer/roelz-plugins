"""Rauchtests: wortzeichen.py (Pfade statt Text), mockups.mjs (Szene und Foto-Mockup nicht schwarz, Logo nicht gestaucht),
handy_pruefen.mjs (fängt loading="lazy"). Werden übersprungen, wenn uharfbuzz bzw. Node/Playwright fehlen."""

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))
SKRIPTE = os.path.join(PLUGIN, "scripts")
BSP = os.path.join(os.path.dirname(__file__), "beispiele", "gut")
sys.path.insert(0, SKRIPTE)


def schrift():
    for muster in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/**/*.ttf", "/Library/Fonts/*.ttf", "C:/Windows/Fonts/arial.ttf"):
        treffer = glob.glob(muster, recursive=True)
        if treffer:
            return treffer[0]
    return None


def playwright_da():
    if not shutil.which("node"):
        return False
    r = subprocess.run(["node", "-e", "const {createRequire}=require('module');const r=createRequire(process.argv[1]);"
                        "try{r.resolve('playwright',{paths:[process.cwd(),process.argv[1]]})}catch(e){require.resolve('playwright')}",
                        os.path.join(SKRIPTE, "x.mjs")], capture_output=True, text=True)
    return r.returncode == 0


class Wortzeichen(unittest.TestCase):
    def test_pfade_statt_text(self):
        try:
            import uharfbuzz  # noqa: F401
        except ImportError:
            self.skipTest("uharfbuzz fehlt")
        f = schrift()
        if not f:
            self.skipTest("keine TTF-Schrift gefunden")
        import wortzeichen
        import logo_pruefen
        svg, info = wortzeichen.setzen(f, "HOLM", laufweite=40, paare={"OL": -20})
        self.assertNotIn("<text", svg)
        self.assertEqual(len(info["buchstaben"]), 4)
        d = tempfile.mkdtemp()
        p = os.path.join(d, "logo-quer.svg")
        open(p, "w").write(svg)
        e, _ = logo_pruefen.pruefe_datei(p)
        self.assertEqual([b for b in e["befunde"] if b["schwere"] == "P0"], [])


@unittest.skipUnless(playwright_da(), "Node/Playwright fehlt")
class Mockups(unittest.TestCase):
    def test_szene_und_foto(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "logo"))
        shutil.copy(os.path.join(BSP, "g4-holm-wort-quer.svg"), os.path.join(d, "logo", "logo-quer.svg"))
        shutil.copy(os.path.join(BSP, "g1-schwalbe-zeichen.svg"), os.path.join(d, "logo", "logo-zeichen.svg"))
        Image.new("RGB", (1200, 800), (235, 235, 230)).save(os.path.join(d, "wand.jpg"))
        json.dump({"firma": "Test", "farben": {"grund": "#2b2118"}, "logo": {"quer": "logo/logo-quer.svg", "zeichen": "logo/logo-zeichen.svg"},
                   "szenen": ["visitenkarte"], "fotos": [{"datei": "wand.jpg", "ecken": [[200, 300], [1000, 300], [1000, 460], [200, 460]],
                                                          "logo": "quer", "name": "wand"}]}, open(os.path.join(d, "route.json"), "w"))
        r = subprocess.run(["node", os.path.join(SKRIPTE, "mockups.mjs"), os.path.join(d, "route.json"), os.path.join(d, "m")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        foto = Image.open(os.path.join(d, "m", "wand.png")).convert("L")
        from PIL import ImageStat
        self.assertGreater(ImageStat.Stat(foto).mean[0], 150)  # nicht schwarz (Fehler im Probelauf)
        # Logo nicht gestaucht: dunkle Pixel im Zielfeld haben etwa das Seitenverhältnis des Logos (216 × 60)
        f = foto.width / 1200
        feld = foto.crop((int(200 * f), int(300 * f), int(1000 * f), int(460 * f))).point(lambda v: 255 if v < 128 else 0)
        box = feld.getbbox()
        self.assertIsNotNone(box)
        verhaeltnis = (box[2] - box[0]) / (box[3] - box[1])
        self.assertAlmostEqual(verhaeltnis, 216 / 60, delta=0.4)
        self.assertTrue(os.path.exists(os.path.join(d, "m", "visitenkarte.png")))

    def test_etikett_und_strassenschild(self):
        # Training c4 (Hofladen): Etikett-, Banderole-, Sack- und Straßenschild-Szene rendern, Logo sichtbar, Naturpapier an
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "logo"))
        shutil.copy(os.path.join(BSP, "g4-holm-wort-quer.svg"), os.path.join(d, "logo", "logo-quer.svg"))
        shutil.copy(os.path.join(BSP, "g1-schwalbe-zeichen.svg"), os.path.join(d, "logo", "logo-zeichen.svg"))
        szenen = ["etikett-glas", "banderole", "sack", "strassenschild"]
        json.dump({"firma": "Test", "farben": {"grund": "#2b2118", "text": "#2b2118", "papier": "#efeae0"}, "papierart": "ungestrichen",
                   "logo": {"quer": "logo/logo-quer.svg", "zeichen": "logo/logo-zeichen.svg"},
                   "etikett": {"honig": {"titel": "Honig"}}, "szenen": szenen}, open(os.path.join(d, "route.json"), "w"))
        r = subprocess.run(["node", os.path.join(SKRIPTE, "mockups.mjs"), os.path.join(d, "route.json"), os.path.join(d, "m")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("unbekannte Szene", r.stderr + r.stdout)
        from PIL import ImageStat
        for s in szenen:
            bild = Image.open(os.path.join(d, "m", s + ".png")).convert("L")
            self.assertGreater(ImageStat.Stat(bild).stddev[0], 12, s)  # nicht leer/einfarbig

    def test_eigene_szenen_social_website(self):
        # Kritik c1/c2: Baukasten-Mockups → route-eigene Szenen, Social mit Bildraster, Website-Hero mit Bildfläche
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "logo"))
        os.makedirs(os.path.join(d, "szenen"))
        shutil.copy(os.path.join(BSP, "g4-holm-wort-quer.svg"), os.path.join(d, "logo", "logo-quer.svg"))
        shutil.copy(os.path.join(BSP, "g1-schwalbe-zeichen.svg"), os.path.join(d, "logo", "logo-zeichen.svg"))
        open(os.path.join(d, "szenen", "brett.html"), "w").write(
            '<style>.b{position:absolute;left:200px;top:300px;width:1000px;height:200px;background:var(--akzent)}'
            '.b img{height:120px;margin:40px}</style><div class="b papier"><img src="{{logo:zeichen:#222222}}"><b>{{firma}}</b></div>')
        json.dump({"firma": "Test", "farben": {"grund": "#2b2118", "akzent": "#c9a227"},
                   "logo": {"quer": "logo/logo-quer.svg", "zeichen": "logo/logo-zeichen.svg"},
                   "bildsprache": [{"motiv": "Hände am Werkstück"}, "Werkbank im Seitenlicht"],
                   "eigen": [{"name": "brett", "html": "szenen/brett.html"}], "szenen": ["social", "website"]},
                  open(os.path.join(d, "route.json"), "w"))
        r = subprocess.run(["node", os.path.join(SKRIPTE, "mockups.mjs"), os.path.join(d, "route.json"), os.path.join(d, "m")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("route-eigene Szene", r.stderr)  # nur 1 eigene Szene → Warnung
        from PIL import ImageStat
        for s in ("brett", "social", "website"):
            bild = Image.open(os.path.join(d, "m", s + ".png")).convert("L")
            self.assertGreater(ImageStat.Stat(bild).stddev[0], 12, s)

    def test_foto_szene_material(self):
        # Kritik Runde 2: Szenen waren flache Clipart. szene_foto.mjs setzt das Logo mit Material ins Foto:
        # Logo-Fläche dunkler als die Umgebung, Maserung bleibt darin sichtbar, Gravur ≠ Stempel; mehrere Flächen (Karten).
        import numpy as np
        from PIL import ImageStat
        d = tempfile.mkdtemp()
        rng = np.random.default_rng(1)
        y = np.arange(600)[:, None]
        x = np.arange(900)[None, :]
        holz = 170 + 25 * np.sin(x / 9.0 + 3 * np.sin(y / 60.0)) + rng.normal(0, 6, (600, 900))
        rgb = np.stack([holz, holz * 0.78, holz * 0.55], -1).clip(0, 255).astype("uint8")
        Image.fromarray(rgb).save(os.path.join(d, "holz.jpg"), quality=92)
        shutil.copy(os.path.join(BSP, "g1-schwalbe-zeichen.svg"), os.path.join(d, "zeichen.svg"))
        ecken = [[300, 150], [600, 170], [590, 450], [310, 440]]
        werte = {}
        for art in ("gravur", "stempel"):
            json.dump({"foto": "holz.jpg", "flaechen": [{"ecken": ecken, "logo": "zeichen.svg", "art": art, "rand": 0.05}]},
                      open(os.path.join(d, art + ".json"), "w"))
            ziel = os.path.join(d, art + ".png")
            r = subprocess.run(["node", os.path.join(SKRIPTE, "szene_foto.mjs"), os.path.join(d, art + ".json"), ziel, "--breite", "900"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            bild = np.asarray(Image.open(ziel).convert("RGB")).astype(float)
            grund = np.asarray(Image.open(os.path.join(d, "holz.jpg")).convert("RGB")).astype(float)
            diff = np.abs(bild - grund).sum(-1)
            logo = diff > 40
            self.assertGreater(logo.sum(), 2000, art)                                  # Logo ist da
            self.assertLess(bild[logo].mean(), grund[logo].mean() - 25, art)          # dunkler als das Holz darunter
            self.assertGreater(bild[logo].mean(-1).std(), 8, art)                     # nicht flach: Maserung/Fleckigkeit
            ys, xs = np.nonzero(logo)
            self.assertTrue(250 < xs.mean() < 650 and 120 < ys.mean() < 480, art)    # in der Zielfläche
            werte[art] = (bild, logo)
        beide = werte["gravur"][1] | werte["stempel"][1]
        self.assertGreater(np.abs(werte["gravur"][0] - werte["stempel"][0])[beide].mean(), 15)
        # mehrere Flächen über mockups.mjs: drei Karten auf einem Foto
        os.makedirs(os.path.join(d, "logo"))
        shutil.copy(os.path.join(BSP, "g4-holm-wort-quer.svg"), os.path.join(d, "logo", "logo-quer.svg"))
        karten = [{"ecken": [[60 + i * 280, 200], [300 + i * 280, 210], [295 + i * 280, 360], [55 + i * 280, 350]],
                   "logo": "quer", "art": "karte", "karte": "#f4f1ea"} for i in range(3)]
        json.dump({"firma": "Test", "logo": {"quer": "logo/logo-quer.svg"}, "szenen": [], "eigen": [],
                   "fotos": [{"datei": "holz.jpg", "name": "karten", "flaechen": karten}]}, open(os.path.join(d, "route.json"), "w"))
        r = subprocess.run(["node", os.path.join(SKRIPTE, "mockups.mjs"), os.path.join(d, "route.json"), os.path.join(d, "m"), "--breite", "900"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        k = Image.open(os.path.join(d, "m", "karten.png")).convert("L")
        for i in range(3):
            feld = k.crop((100 + i * 280, 230, 250 + i * 280, 330))
            self.assertGreater(ImageStat.Stat(feld).mean[0], 190, i)                  # helle Karte auf dunklerem Holz

    def test_foto_szene_maske_bricht_an_fuge(self):
        # Kritik Runde 3: Brandzeichen lief scharf über Brettfugen. Mit "maske" (je Brett ein Polygon) bleibt die Fuge frei,
        # das Material wirkt weiter (dunkler als das Holz), außerhalb der Maske bleibt das Foto unverändert.
        import numpy as np
        d = tempfile.mkdtemp()
        holz = np.full((400, 600, 3), (200, 160, 110), "uint8")
        Image.fromarray(holz).save(os.path.join(d, "holz.png"))
        open(os.path.join(d, "block.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect width="10" height="10" fill="#222"/></svg>')
        maske = [[[0, 0], [290, 0], [290, 400], [0, 400]], [[310, 0], [600, 0], [600, 400], [310, 400]]]
        json.dump({"foto": "holz.png", "flaechen": [{"ecken": [[150, 50], [450, 50], [450, 350], [150, 350]], "logo": "block.svg",
                                                     "art": "brand", "rand": 0.0, "maske": maske}]}, open(os.path.join(d, "s.json"), "w"))
        ziel = os.path.join(d, "s.png")
        r = subprocess.run(["node", os.path.join(SKRIPTE, "szene_foto.mjs"), os.path.join(d, "s.json"), ziel, "--breite", "600"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        b = np.asarray(Image.open(ziel).convert("L")).astype(float)
        self.assertLess(b[150:250, 200:260].mean(), 120)                  # Brand links der Fuge
        self.assertLess(b[150:250, 340:400].mean(), 120)                  # und rechts davon
        self.assertGreater(b[150:250, 294:306].mean(), 150)               # Fuge bleibt Holz

    def test_handy_pruefen_faengt_lazy(self):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "s.html"), "w").write('<!doctype html><meta name=viewport content="width=device-width"><p>Routen-Seite mit genug Text für die Vorschau.</p><img loading="lazy" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="x">')
        r = subprocess.run(["node", os.path.join(SKRIPTE, "handy_pruefen.mjs"), os.path.join(d, "s.html"), os.path.join(d, "p")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("lazy", r.stdout)


if __name__ == "__main__":
    unittest.main()
