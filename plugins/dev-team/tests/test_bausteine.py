"""Bausteine der Fach-Skills (3.93): holen.py, spiel.mjs, logo_bauen.py, fertig.mjs, szene_kern.py, schnitt.py – ohne Netz."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lauf(*befehl, **k):
    return subprocess.run([str(b) for b in befehl], capture_output=True, text=True, timeout=120, **k)


def da(paket):
    import importlib.util
    return importlib.util.find_spec(paket) is not None


class Bausteine(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.t, True)

    def test_skills_nennen_nur_vorhandene_dateien(self):
        # Ein falscher Pfad im Skill kostet jeden Lauf Suchzeit
        for skill, fach in (("spiel", "spiel"), ("ci", "ci"), ("website", "website"), ("video", "video"), ("design", None)):
            text = open(os.path.join(W, "skills", skill, "SKILL.md"), encoding="utf-8").read()
            for pfad in re.findall(r"<P>/([\w./-]+\.(?:py|mjs|sh|md))", text):
                self.assertTrue(os.path.exists(os.path.join(W, pfad)), "%s: %s" % (skill, pfad))
            for pfad in re.findall(r"`((?:wissen|scripts|vorlagen)/[\w./-]+\.(?:py|mjs|sh|md))", text):
                orte = [os.path.join(W, "fach", fach or "website", pfad), os.path.join(W, pfad)]
                self.assertTrue(any(map(os.path.exists, orte)), "%s: %s" % (skill, pfad))

    def test_kein_wissen_verloren(self):
        # Simon, 22.12.2026: „ohne wissensverlust“ – die alten Fassungen liegen vollständig unter wissen/
        spiel = open(os.path.join(W, "fach/spiel/wissen/gruendlicher-weg.md"), encoding="utf-8").read()
        for titel in ("0. Einrichten", "1. Idee (Stopp 1)", "2. Technik wählen", "3. Durchstich (Stopp 1b)", "4. Fertig bauen", "5. Prüfen (jede Fassung)", "6. Übergabe (Stopp 2)"):
            self.assertIn("## " + titel, spiel)
        self.assertIn("Fein rendern, einmal", open(os.path.join(W, "fach/video/wissen/schneller-weg-von-hand.md"), encoding="utf-8").read())

    def test_spiel_neu_legt_start_an_und_ueberschreibt_nicht(self):
        z = os.path.join(self.t, "spiele", "probe")
        p = lauf("node", os.path.join(W, "fach/spiel/scripts/spiel.mjs"), "neu", z)
        self.assertEqual(p.returncode, 0, p.stderr)
        for n in ("index.html", "kern.js", "spiel.js", "kern.css", "CREDITS.md"):
            self.assertTrue(os.path.exists(os.path.join(z, n)), n)
        with open(os.path.join(z, "spiel.js"), "w") as f:
            f.write("meins")
        lauf("node", os.path.join(W, "fach/spiel/scripts/spiel.mjs"), "neu", z)
        self.assertEqual(open(os.path.join(z, "spiel.js")).read(), "meins")

    def test_startspiel_ohne_fremde_server(self):
        o = os.path.join(W, "fach/spiel/vorlagen/start")
        for n in os.listdir(o):
            if n.endswith((".html", ".js", ".css")):
                self.assertNotRegex(open(os.path.join(o, n), encoding="utf-8").read(), r"(src|href)=[\"']https?://|import .*https?://|fetch\(")

    def test_recht_vorlage_markiert_und_ueberschreibt_nicht(self):
        s = os.path.join(self.t, "website", "probe", "site")
        os.makedirs(s)
        with open(os.path.join(s, "datenschutz.html"), "w") as f:
            f.write("alt")
        b = ("node", os.path.join(W, "fach/website/scripts/fertig.mjs"), s, "--recht", json.dumps({"name": "A <b>&", "ort": "Musterort"}))
        p = lauf(*b)
        self.assertEqual(p.returncode, 0, p.stderr)
        t = open(os.path.join(s, "impressum.html"), encoding="utf-8").read()
        self.assertIn("A &lt;b&gt;&amp;", t)
        self.assertIn('class="offen"', t)
        self.assertEqual(open(os.path.join(s, "datenschutz.html")).read(), "alt")

    def test_python_bausteine_erklaeren_sich(self):
        for n in ("scripts/holen.py", "fach/ci/scripts/logo_bauen.py", "fach/video/scripts/schnitt.py", "fach/video/scripts/szene_kern.py", "fach/video/scripts/haus.py"):
            with open(os.path.join(W, n), encoding="utf-8") as f:
                q = f.read()
            compile(q, n, "exec")
            self.assertGreater(len(q.split('"""')[1]), 400, n)

    def test_haus_kopf_stimmt_mit_dem_bau(self):
        # Das Modell liest nur den Kopf: Was dort steht, muss es geben, und das Beispiel darf nichts anderes benutzen
        import ast
        q = open(os.path.join(W, "fach/video/scripts/haus.py"), encoding="utf-8").read()
        kopf, baum = q.split('"""')[1], ast.parse(q)
        klasse = next(k for k in baum.body if isinstance(k, ast.ClassDef) and k.name == "Haus")
        bau = next(k for k in klasse.body if getattr(k, "name", "") == "__init__")
        angaben = {a.arg for a in bau.args.args} - {"self"}
        for name in re.findall(r"(\w+)=", kopf.split("h = Haus(")[1].split("\n         Oben")[0]):
            self.assertIn(name, angaben)
        eigen = {k.name for k in klasse.body if isinstance(k, ast.FunctionDef)} | {k.attr for k in ast.walk(klasse) if isinstance(k, ast.Attribute) and isinstance(k.value, ast.Name) and k.value.id == "self"}
        beispiel = open(os.path.join(W, "fach/video/vorlagen/start/haus.py"), encoding="utf-8").read()
        for name in re.findall(r"\bh\.(\w+)", kopf + beispiel):
            self.assertIn(name, eigen)
        self.assertIn("MIT, Lizenztext in LIZENZEN.md", kopf)
        self.assertIn("(c) 2026 Nyxera0x", open(os.path.join(W, "fach/video/scripts/LIZENZEN.md"), encoding="utf-8").read())

    @unittest.skipUnless(da("PIL") and da("numpy"), "braucht pillow und numpy")
    def test_himmel_nimmt_nie_den_schwarzen_ausschnitt(self):
        from pathlib import Path
        import numpy as np
        from PIL import Image
        sys.path.insert(0, os.path.join(W, "fach/video/scripts"))
        import schnitt
        with tempfile.TemporaryDirectory() as t:
            unruhig = (np.random.default_rng(1).integers(0, 255, (90, 160, 3))).astype("u1"); Image.fromarray(unruhig).save(os.path.join(t, "nah-aus.png"))
            Image.fromarray(np.zeros((90, 160, 3), "u1")).save(os.path.join(t, "nah-an.png"))      # fein: nur der Ausschnitt gerechnet
            st = object.__new__(schnitt.Station); st.W, st.H, st.d, st.ordner = 160, 90, {}, Path(t); st.alle = {"nah": {"aus": [220, 230, 234], "an": [220, 230, 234]}}
            self.assertEqual(st.himmel([220, 230, 234])[0].tolist(), [220, 230, 234])      # keine Hausansicht: Grundfarbe
            Image.fromarray(np.full((90, 160, 3), (180, 200, 230), "u1")).save(os.path.join(t, "ganz-aus.png")); st._himmel = {}; st.alle["ganz"] = {"aus": [220, 230, 234]}
            self.assertEqual(st.himmel([220, 230, 234])[45].round().tolist(), [180, 200, 230])

    @unittest.skipUnless(da("PIL") and da("numpy") and da("scipy") and shutil.which("ffmpeg"), "braucht pillow, numpy, scipy, ffmpeg")
    def test_schnitt_deckt_entlang_der_karte_auf(self):
        import numpy as np
        from PIL import Image
        a = os.path.join(self.t, "video", "x", "arbeit")
        g = os.path.join(a, "bilder", "grob")
        os.makedirs(g)
        Image.new("RGB", (640, 360), (200, 200, 200)).save(os.path.join(g, "1-a-aus.png"))
        an = np.full((360, 640, 3), 200, "u1")
        an[150:210, 300:620] = (200, 30, 30)
        Image.fromarray(an).save(os.path.join(g, "1-a-an.png"))
        k = np.zeros((360, 640), "u2")
        k[150:210, 300:620] = (np.linspace(.1, 1, 320) * 65535).astype("u2")
        Image.fromarray(k).save(os.path.join(g, "1-a-karte.png"))
        sys.path.insert(0, os.path.join(W, "fach/video/scripts"))
        import schnitt
        schriften = [os.path.join(p, n) for p, _, d in os.walk("/usr/share/fonts") for n in d if n.endswith(".ttf")]
        if not schriften:
            self.skipTest("keine Schrift im System")
        d = {"name": "x", "schrift": schriften[0], "stationen": [{"bild": "1-a", "dauer": 2, "titel": "Test", "ablauf": [0.5, 1.5], "fahrt": [1, 1], "fliesst": 0}]}
        from pathlib import Path
        s = schnitt.Station(d, d["stationen"][0], Path(a), False, 640, 360)
        rot = lambda t: (np.asarray(s.bild(t))[180, 310:610, 1] < 100).mean()
        self.assertEqual(rot(0.2), 0)
        self.assertAlmostEqual(rot(1.0), .5, delta=.12)
        self.assertGreater(rot(1.9), .95)
        with open(os.path.join(a, "drehbuch.json"), "w") as f:
            json.dump(d, f)
        p = lauf(sys.executable, os.path.join(W, "fach/video/scripts/schnitt.py"), "film", os.path.join(a, "drehbuch.json"))
        self.assertEqual(p.returncode, 0, p.stderr[-800:])
        self.assertTrue(os.path.getsize(os.path.join(a, "x-grob.mp4")) > 2000)

    def test_holen_sammelt_mehrfach_genannte_schalter(self):
        quelle = open(os.path.join(W, "scripts/holen.py"), encoding="utf-8").read()
        self.assertIn('nargs="+", action="extend"', quelle)   # --schrift A --schrift B holte nur B
        self.assertIn('encoding="utf-8", errors="replace"', quelle)   # Windows-Konsole

    def test_exportieren_liefert_kleinfassung(self):
        quelle = open(os.path.join(W, "fach/ci/scripts/exportieren.py"), encoding="utf-8").read()
        self.assertRegex(quelle, r'for v in \("quer", "gestapelt", "zeichen", "klein"\)')

    @unittest.skipUnless(da("numpy") and da("PIL") and da("scipy") and shutil.which("ffmpeg"), "numpy, Pillow, scipy oder ffmpeg fehlt")
    def test_film_mit_ton_und_fehlender_ton(self):
        from PIL import Image
        a = os.path.join(self.t, "video", "x", "arbeit")
        os.makedirs(os.path.join(a, "bilder", "grob"))
        Image.new("RGB", (640, 360), "#ccc").save(os.path.join(a, "bilder", "grob", "1-aus.png"))
        lauf("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=1", os.path.join(a, "ton.wav"))
        schriften = [os.path.join(o, f) for o, _, fs in os.walk("/usr/share/fonts") for f in fs if f.endswith(".ttf")]
        if not schriften:
            self.skipTest("keine Schrift da")
        d = {"name": "x", "fps": 10, "schrift": schriften[0], "stationen": [{"bild": "1", "dauer": 2, "titel": "A"}], "ton": [{"datei": "ton.wav", "ab": .2, "laut": .5}]}
        pfad = os.path.join(a, "drehbuch.json")
        json.dump(d, open(pfad, "w", encoding="utf-8"))
        r = lauf(sys.executable, os.path.join(W, "fach/video/scripts/schnitt.py"), "film", pfad)
        self.assertEqual(r.returncode, 0, r.stderr[-400:])
        film = os.path.join(a, "x-grob.mp4")
        self.assertIn("audio", lauf("ffprobe", "-v", "error", "-show_entries", "stream=codec_type", film).stdout)
        d["ton"].append({"datei": "sprecher.wav"})
        json.dump(d, open(pfad, "w", encoding="utf-8"))
        r = lauf(sys.executable, os.path.join(W, "fach/video/scripts/schnitt.py"), "film", pfad)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sprecher.wav", r.stderr)

    @unittest.skipUnless(da("numpy") and da("PIL") and da("scipy"), "numpy, Pillow oder scipy fehlt")
    def test_schnitt_wischt_bei_anderer_kamera(self):
        import numpy as np
        from PIL import Image, ImageDraw
        sys.path.insert(0, os.path.join(W, "fach/video/scripts"))
        import schnitt

        def bild(kasten, hell):
            im = Image.new("RGB", (640, 360), (hell,) * 3)
            ImageDraw.Draw(im).rectangle(kasten, fill=(hell // 3,) * 3)
            return im
        tag, nacht, nah = bild((300, 80, 500, 260), 220), bild((300, 80, 500, 260), 60), bild((120, 20, 380, 350), 220)
        self.assertTrue(schnitt.gleicher_blick(tag, nacht))
        self.assertFalse(schnitt.gleicher_blick(tag, nah))
        halb = np.asarray(schnitt.wischen(tag, nacht, .5))
        self.assertLess(halb[10, 5, 0], 90)
        self.assertGreater(halb[10, 630, 0], 200)


if __name__ == "__main__":
    unittest.main()
