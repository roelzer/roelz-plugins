"""Designer holt echte Vorbilder und vergleicht im Bild (Messung 10.12.2026): die Werkzeuge, auf die designer.md
verweist, müssen da sein und laufen."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TEXT = open(os.path.join(PLUGIN, "agents", "designer.md"), encoding="utf-8").read()


def playwright_da():
    return subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, cwd=PLUGIN).returncode == 0


class Verweise(unittest.TestCase):
    def test_skripte_aus_dem_designer_gibt_es(self):
        pfade = set(re.findall(r"<Plugin>/([\w/.-]+\.mjs)", TEXT))
        self.assertIn("fach/website/scripts/foto.mjs", pfade)
        self.assertIn("scripts/vergleichsblatt.mjs", pfade)
        for p in pfade:
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, p)), p)

    def test_vorbilder_gesehen_und_referenz_pflicht(self):
        self.assertIn("nicht aus dem Gedächtnis", TEXT)
        self.assertIn("design/referenz/index.html", TEXT)
        self.assertIn("Mindestens zwei Runden", TEXT)


@unittest.skipUnless(shutil.which("node") and playwright_da(), "node/Playwright fehlt")
class Vergleichsblatt(unittest.TestCase):
    def test_legt_bilder_nebeneinander(self):
        d = tempfile.mkdtemp()
        png = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                            "1f15c4890000000d49444154789c6360f8cfc00000030101005c2b8f3d0000000049454e44ae426082")
        bilder = []
        for n in ("a", "b"):
            os.makedirs(os.path.join(d, n))
            p = os.path.join(d, n, "bild.png"); open(p, "wb").write(png); bilder.append(p)
        ziel = os.path.join(d, "blatt.jpg")
        r = subprocess.run(["node", os.path.join(PLUGIN, "scripts", "vergleichsblatt.mjs"), ziel, *bilder, "--breite", "200"],
                           capture_output=True, text=True, timeout=90, cwd=PLUGIN)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreater(os.path.getsize(ziel), 500)

    def test_fehlendes_bild_meldet_fehler(self):
        r = subprocess.run(["node", os.path.join(PLUGIN, "scripts", "vergleichsblatt.mjs"), "/tmp/x.jpg", "/nicht/da.png"],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 2)
        self.assertIn("fehlt", r.stderr)


if __name__ == "__main__":
    unittest.main()
