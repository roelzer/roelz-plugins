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

    def test_kino_ton_schreibt_hoerbare_spur(self):
        if not da("numpy"):
            self.skipTest("numpy fehlt")
        z = os.path.join(self.t, "ton.wav")
        p = lauf(sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import kino_ton as T; t = T.Spur(2); t.klick(-.01); t.klick(.5); "
                 "t.prasseln(.2, 1.5); t.wisch(0, 1); t.meer(0, 2); t.tief(0, 2); t.schlag(1); t.horn(1.2); t.schreibe(sys.argv[2])", os.path.join(W, "fach/video/scripts"), z)
        self.assertEqual(p.returncode, 0, p.stderr)
        import wave
        import numpy as np
        with wave.open(z) as w:
            self.assertEqual((w.getnframes(), w.getnchannels()), (2 * 48000, 2))
            x = np.frombuffer(w.readframes(w.getnframes()), "<i2")
        self.assertTrue(8000 < np.abs(x).max() < 32767)
        self.assertEqual(lauf(sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import kino_ton as T; t = T.Spur(.4); t.klick(.1); t.schreibe(sys.argv[2])",
                              os.path.join(W, "fach/video/scripts"), z).returncode, 0, "kurze Spur")

    @unittest.skipUnless(da("numpy") and da("PIL") and shutil.which("ffmpeg"), "numpy, Pillow oder ffmpeg fehlt")
    def test_kino_film_aus_bildern_und_luecke_faellt_auf(self):
        from PIL import Image
        for n, g, z in (("A", (64, 36), 12), ("B", (32, 18), 12)):
            os.makedirs(os.path.join(self.t, n))
            for i in range(z):
                Image.new("RGB", g, (i * 20, 40, 90)).save(os.path.join(self.t, n, "%04d.png" % i))
        ton = os.path.join(self.t, "t.wav"); skript = os.path.join(W, "fach/video/scripts/kino_ton.py"); ziel = os.path.join(self.t, "f.mp4")
        lauf(sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import kino_ton as T; t = T.Spur(1); t.klick(.1); t.schreibe(sys.argv[2])", os.path.dirname(skript), ton)
        p = lauf(sys.executable, skript, "film", self.t, "A,B", ton, ziel)
        self.assertEqual(p.returncode, 0, p.stderr)
        q = lauf("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_frames", "-of", "csv=p=0", ziel)
        self.assertEqual(q.stdout.strip(), "64,36,24")
        for alt in ("kurz", [1]):
            with open(os.path.join(self.t, "B", "stand.json"), "w") as f:
                json.dump({"%04d" % i: alt if i == 11 else [2] for i in range(12)}, f)
            self.assertIn("mischt", lauf(sys.executable, skript, "film", self.t, "A,B", ton, ziel).stderr)
        os.remove(os.path.join(self.t, "B", "0005.png"))
        p = lauf(sys.executable, skript, "film", self.t, "A,B", ton, ziel)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nicht vollständig", p.stderr)

    @unittest.skipUnless(da("bpy") and da("numpy"), "Blender (bpy) fehlt")
    def test_kino_kern_rechnet_bewegte_teile_und_setzt_fort(self):
        skript = os.path.join(self.t, "s.py")
        with open(skript, "w") as f:
            f.write("""import sys; sys.path.insert(0, %r)
import kino_kern as K, numpy as np
s = K.neu(); d = ((.01, .01, .02), 50, 100); K.nachthimmel(s, d); v = K.stein(2, 2, seg=8, material=K.teile_material(dunst=d))
o = np.array([[x, y, 0] for x in range(-6, 7, 2) for y in range(-6, 7, 2)], float); n = len(o)
K.Schwarm("t", v, o, farbe=np.tile([.8, .02, .02], (n, 1)), bewege=lambda t: (o + [0, 0, 30 * t], o * 0, o * 0 + 1))
K.licht((5, -5, 12), (0, 0, 0), (5, 5), 4000, (1, 1, 1)); c = K.kamera(s, 35, .5); K.fahrt(c, [(0, (0, -22, 10), (0, 0, 0), 22, 35), (1, (0, -20, 10), (0, 0, 0), 20, 35)], 1)
K.rechnen(s, "A", sys.argv[1], [0, 12], 96, 4); K.rechnen(s, "A", sys.argv[1], [0, 12], 96, 4)
print("GROESSER"); K.rechnen(s, "A", sys.argv[1], [0], 64, 4, hoehe=96)
print("KNAPP"); s.cycles.time_limit = .001; K.rechnen(s, "K", sys.argv[1], [0], 64, 4); s.cycles.time_limit = 0; K.rechnen(s, "K", sys.argv[1], [0], 64, 4)
im = K.bpy.data.images.new("h", 4, 4); K.bpy.ops.mesh.primitive_uv_sphere_add(radius=.1); k = K.bpy.context.object; k.data.materials.append(K.haut_material(im)); K.bpy.context.view_layer.update()
r = np.random.default_rng(1); ort, _ = K.verteile(*K.flaeche(k), 200, r); h = K.straehnen("haar", k, ort, .02, lambda w: np.tile([0, -1., 0], (len(w), 1)), r)
assert len(h.data.curves) == 200; assert K.tropfen(k, 50, r).n == 50; K.dunst_auf(k.data.materials[0], d); print("KOERPER")
""" % os.path.join(W, "fach/video/scripts"))
        p = lauf(sys.executable, skript, self.t)
        self.assertEqual(p.returncode, 0, p.stderr[-800:])
        erst, rest = p.stdout.split("GROESSER"); groesser, knapp = rest.split("KNAPP")
        self.assertEqual(erst.count("BILD A"), 2, "fertige Bilder werden übersprungen")
        self.assertEqual(groesser.count("BILD A"), 1, "andere Größe wird neu gerechnet")
        self.assertEqual((knapp.count("BILD K"), knapp.count("Zeit abgelaufen, wird")), (2, 1), "abgebrochenes Bild gilt nicht als fertig")
        self.assertIn("KOERPER", knapp)
        from PIL import Image
        import numpy as np
        self.assertEqual(Image.open(os.path.join(self.t, "A", "0000.png")).size, (64, 96))
        a, b = (np.asarray(Image.open(os.path.join(self.t, "A", n)).convert("RGB").resize((96, 54)), float) for n in ("0000.png", "0012.png"))
        self.assertGreater(a[..., 0].mean(), a[..., 2].mean() + 10, "Teile haben ihre eigene Farbe")
        self.assertGreater(np.abs(a - b).mean(), 8, "Teile bewegen sich mit der Zeit")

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
        for n in ("scripts/holen.py", "fach/ci/scripts/logo_bauen.py", "fach/video/scripts/schnitt.py", "fach/video/scripts/szene_kern.py", "fach/video/scripts/haus.py", "fach/video/scripts/kino_kern.py", "fach/video/scripts/kino_ton.py", "fach/video/vorlagen/start/kino_schiff.py"):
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
