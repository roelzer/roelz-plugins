"""Renderbudget (scripts/render_budget.py, 3.90): Ein Auftrag wartet nicht mehr endlos auf Blender-Bilder.
Blender selbst wird durch eine Attrappe ersetzt, damit der Test ohne Installation läuft."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

SKRIPT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "video", "scripts", "render_budget.py"))
ATTRAPPE = '''
import sys, time, types
class L(list): pass
class C: time_limit = 0; use_denoising = False
class R: engine = "CYCLES"
class S: cycles = C(); render = R()
h = types.ModuleType("bpy.app.handlers")
h.persistent = lambda f: f
for n in ("render_init", "render_write", "render_complete", "render_cancel"): setattr(h, n, L())
app = types.ModuleType("bpy.app"); app.handlers = h; app.__path__ = []
data = types.SimpleNamespace(scenes=[S()])
sys.modules["bpy.app"] = app; sys.modules["bpy.app.handlers"] = h
def rendern(dauer):
    for f in h.render_init: f()
    time.sleep(dauer)
    for n in ("render_write", "render_complete"):
        for f in getattr(h, n): f()
'''


class Renderbudget(unittest.TestCase):
    def setUp(self):
        self.d = os.path.realpath(tempfile.mkdtemp())
        os.makedirs(os.path.join(self.d, "attrappe"))
        with open(os.path.join(self.d, "attrappe", "bpy.py"), "w") as f:
            f.write(ATTRAPPE)

    def lauf(self, ordner, code, **env):
        pfad = os.path.join(self.d, ordner, "arbeit", "s.py")
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w") as f:
            f.write("import bpy, sys\n" + code)
        e = dict(os.environ, PYTHONPATH=os.path.join(self.d, "attrappe"), **env)
        return subprocess.run([sys.executable, SKRIPT, pfad, "--", "7"], capture_output=True, text=True, env=e)

    def test_bild_wird_gedeckelt_und_gebucht(self):
        r = self.lauf("website/x", "bpy.rendern(0.2); c = bpy.data.scenes[0].cycles; print('grenze', c.time_limit, c.use_denoising, sys.argv[1:])")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("grenze 60.0 True ['--', '7']", r.stdout)
        with open(os.path.join(self.d, "website/x/arbeit/render-zeit.json")) as f:
            self.assertGreaterEqual(json.load(f)["sekunden"], 0.2)

    def test_video_hat_fuenfzehn_minuten(self):
        r = self.lauf("video/x", "bpy.rendern(0); print('grenze', bpy.data.scenes[0].cycles.time_limit)")
        self.assertIn("grenze 60", r.stdout)
        self.assertIn("von 15 Minuten", r.stdout)

    def test_schneller_auftrag_hat_drei_minuten(self):
        os.makedirs(os.path.join(self.d, "website/x/arbeit"))
        with open(os.path.join(self.d, "website/x/arbeit/umfang.md"), "w") as f:
            f.write("umfang: schnell\n")
        r = self.lauf("website/x", "bpy.rendern(0); print('grenze', bpy.data.scenes[0].cycles.time_limit)")
        self.assertIn("grenze 30", r.stdout)
        self.assertIn("von 3 Minuten", r.stdout)

    def test_eigene_kleinere_grenze_bleibt(self):
        r = self.lauf("website/x", "bpy.data.scenes[0].cycles.time_limit = 5; bpy.rendern(0); print('grenze', bpy.data.scenes[0].cycles.time_limit)")
        self.assertIn("grenze 5", r.stdout)

    def test_verbraucht_stoppt_auch_im_naechsten_lauf(self):
        r = self.lauf("website/x", "bpy.rendern(0.3); bpy.rendern(0.1); print('nie')", RENDER_MINUTEN="0.004")
        self.assertEqual(r.returncode, 4)
        self.assertIn("RENDERZEIT VERBRAUCHT", r.stderr)
        self.assertNotIn("nie", r.stdout)
        self.assertEqual(self.lauf("website/x", "print('nie')", RENDER_MINUTEN="0.004").returncode, 4)
        # Der nächste Auftrag hat sein eigenes Budget
        self.assertEqual(self.lauf("website/y", "bpy.rendern(0)", RENDER_MINUTEN="0.004").returncode, 0)

    def test_einzelbild_zaehlt_einmal(self):
        self.lauf("website/x", "bpy.rendern(0); bpy.rendern(0)")
        with open(os.path.join(self.d, "website/x/arbeit/render-zeit.json")) as f:
            self.assertEqual(json.load(f)["bilder"], 2)

    def test_mehr_minuten_nur_mit_simons_satz(self):
        code = "bpy.rendern(0); print('grenze', bpy.data.scenes[0].cycles.time_limit)"
        os.makedirs(os.path.join(self.d, "video/x/arbeit"))
        umfang = os.path.join(self.d, "video/x/arbeit/umfang.md")
        for text in ("", "umfang: schnell\n", "umfang: gründlich\n"):
            with open(umfang, "w", encoding="utf-8") as f:
                f.write(text)
            r = self.lauf("video/x", code, RENDER_MINUTEN="600")
            self.assertIn("grenze 60", r.stdout, text)
            self.assertIn("gilt nicht", r.stderr, text)
        with open(umfang, "w", encoding="utf-8") as f:
            f.write("umfang: gründlich\nquelle: „hau mich vom Hocker, bis 8 Uhr“\n")
        self.assertIn("grenze 7200.0", self.lauf("video/x", code, RENDER_MINUTEN="600").stdout)

    def test_laufendes_bild_ist_vorab_reserviert(self):
        # Ein zweiter Lauf sieht die Zeit des ersten schon, bevor dessen Bild fertig ist
        r = self.lauf("website/x", "h = sys.modules['bpy.app.handlers']; h.render_init[0]()\n"
                      "import json, os; print('stand', json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'render-zeit.json')))['sekunden'])")
        self.assertIn("stand 60", r.stdout, r.stderr)

    def test_nach_langer_pause_neu_und_aus_zaehlt_nicht(self):
        datei = os.path.join(self.d, "website/x/arbeit/render-zeit.json")
        os.makedirs(os.path.dirname(datei))
        with open(datei, "w") as f:
            json.dump({"sekunden": 9999, "bilder": 5, "zuletzt": 1}, f)
        self.assertEqual(self.lauf("website/x", "bpy.rendern(0)").returncode, 0)
        import time
        with open(datei, "w") as f:
            json.dump({"sekunden": 9999, "bilder": 5, "zuletzt": int(time.time())}, f)
        self.assertEqual(self.lauf("website/x", "bpy.rendern(0)").returncode, 4)
        self.assertEqual(self.lauf("website/x", "bpy.rendern(0)", RENDER_MINUTEN="aus").returncode, 0)

    def test_blender_sh_startet_ueber_das_budget(self):
        with open(os.path.join(os.path.dirname(SKRIPT), "blender.sh"), encoding="utf-8") as f:
            self.assertIn("render_budget.py", f.read().splitlines()[-1])


if __name__ == "__main__":
    unittest.main()
