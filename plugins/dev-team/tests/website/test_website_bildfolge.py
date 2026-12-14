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

    def test_fahrt_ohne_einrasten_ist_fehler(self):
        """Simon 14.12.2026: ein Wisch fährt zum nächsten Kapitel-Standbild (handwerk.md 1d Punkt 8)."""
        bilder(self.roh)
        site = os.path.join(self.d, "site")
        self.assertEqual(lauf("packen", self.roh, "--ziel", self.ziel, "--handy-aus-mitte").returncode, 0)
        seite = os.path.join(site, "index.html")
        open(seite, "w").write('<canvas data-bildfolge="fahrt/fahrt.json"></canvas><script src="js/seite.js"></script>')
        r = lauf("pruefen", site)
        self.assertEqual(r.returncode, 1)
        self.assertIn("rastet nicht", r.stdout)
        open(seite, "w").write('<section data-buehne data-schritte="0.25,0.5"><div class="strecke"><div class="buehne">'
                               '<canvas data-bildfolge="fahrt/fahrt.json"></canvas></div></div></section>'
                               '<script src="js/schritte.js"></script>')
        r = lauf("pruefen", site)
        self.assertEqual(r.returncode, 0, r.stdout)
        open(seite, "w").write('<section data-buehne data-schritte="0, 0.25"><canvas data-bildfolge="fahrt/fahrt.json">'
                               '</canvas></section><script src="js/schritte.js"></script>')
        self.assertEqual(lauf("pruefen", site).returncode, 0)   # Haltepunkt 0 am Anfang ist kein Fehler

    def test_haltepunkte_helfer(self):
        r = subprocess.run(["node", "-e", "global.window={};global.matchMedia=()=>({matches:false});require(%r);"
                            "console.log(window.Bildfolge.haltepunkte(96,[24,48,71]),window.Bildfolge.kapitel(0.5053,[0,0.2526,0.5053,1]),"
                            "window.Bildfolge.kapitel(0.4,[0,0.5,1]))" % os.path.abspath(JS)], capture_output=True, text=True)
        self.assertEqual(r.stdout.split(), ["0.2526,0.5053,0.7474", "2", "-1"], r.stderr)

    def test_abspieler_syntax(self):
        self.assertEqual(subprocess.run(["node", "--check", JS]).returncode, 0)


if __name__ == "__main__":
    unittest.main()


def _modul():
    import importlib.util
    spec = importlib.util.spec_from_file_location("bildfolge", SKRIPT)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


class Rendern(unittest.TestCase):
    """3.81.2: Rendern in Durchgängen grob nach fein, hält das Zeitbudget (Lauf 13.12.2026 stieß an die Zeitgrenze)."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.ziel = os.path.join(self.d, "bilder")
        self.m = _modul()

    def _lauf(self, s_je_bild, uhr, aufrufe):
        def lauf(von, bis, schritt, env):
            aufrufe.append((von, bis, schritt, env["SAMPLES"], env["RES"]))
            for f in range(von, bis + 1, schritt):
                open(os.path.join(env["OUT"], "f_%04d.png" % f), "w").close()
                uhr[0] += s_je_bild
            return 0
        return lauf

    def _args(self, **k):
        import argparse
        a = dict(szene="szene.py", bilder=90, minuten=40, ziel=self.ziel, res=1080, samples=24, blender=None)
        a.update(k)
        return argparse.Namespace(**a)

    def test_reicht_die_zeit_kommen_alle_bilder_grob_nach_fein(self):
        uhr, aufrufe = [0.0], []
        rc = self.m.rendern(self._args(), self._lauf(20, uhr, aufrufe), lambda: uhr[0])
        self.assertEqual(rc, 0)
        self.assertEqual(len(os.listdir(self.ziel)) - 1, 90)          # plus rendern.json
        self.assertEqual([a[:3] for a in aufrufe], [(0, 89, 8), (89, 89, 1), (4, 89, 8), (2, 89, 4), (1, 89, 2)])
        self.assertEqual(aufrufe[0][3:], ("24", "1080"))

    def test_zu_langsam_hoert_mit_gleichmaessiger_fahrt_auf(self):
        uhr, aufrufe = [0.0], []
        rc = self.m.rendern(self._args(minuten=40), self._lauf(60, uhr, aufrufe), lambda: uhr[0])
        self.assertEqual(rc, 0)
        bilder = sorted(p for p in os.listdir(self.ziel) if p.endswith(".png"))
        nummern = [int(p[2:6]) for p in bilder]
        self.assertEqual(nummern, list(range(0, 90, 4)) + [89])       # 24 Bilder, gleichmäßig, bis zum Endbild
        self.assertLessEqual(uhr[0], 40 * 60)                          # Budget gehalten
        stand = json.load(open(os.path.join(self.ziel, "rendern.json")))
        self.assertIn("Zeitbudget reicht nicht", stand["text"])
        self.assertEqual(stand["s_je_bild"], 60)

    def test_blender_fehler_bricht_ab(self):
        rc = self.m.rendern(self._args(), lambda *a: 1, lambda: 0.0)
        self.assertEqual(rc, 1)
        self.assertIn("FEHLER", json.load(open(os.path.join(self.ziel, "rendern.json")))["text"])

    def test_echter_aufruf_mit_blender_attrappe(self):
        attrappe = os.path.join(self.d, "blender.sh")
        with open(attrappe, "w") as f:
            f.write('shift; shift\nfor i in $(seq $1 $3 $2); do printf "" > "$OUT/f_$(printf %04d $i).png"; done\n')
        r = lauf("rendern", "szene.py", "--ziel", self.ziel, "--bilder", "12", "--blender", attrappe)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len([p for p in os.listdir(self.ziel) if p.endswith(".png")]), 12)
        self.assertIn("Fertig", r.stdout)
