"""Tests für scripts/einbetten.py: Bilder und Stylesheets landen in der Datei, fremde Server sind ein Fehler."""

import os
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "scripts", "einbetten.py")


class Einbetten(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        Image.new("RGB", (3000, 2000), (120, 90, 60)).save(os.path.join(self.d, "gross.png"))
        open(os.path.join(self.d, "a.css"), "w").write("body{background:url(gross.png)}")

    def lauf(self, html):
        open(os.path.join(self.d, "s.html"), "w").write(html)
        ziel = os.path.join(self.d, "aus.html")
        r = subprocess.run([sys.executable, SKRIPT, os.path.join(self.d, "s.html"), ziel, "--breite", "800"], capture_output=True, text=True)
        return r, open(ziel).read()

    def test_alles_eingebettet(self):
        r, aus = self.lauf('<link rel="stylesheet" href="a.css"><img src="gross.png">')
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn('src="gross.png"', aus)
        self.assertEqual(aus.count("data:image/jpeg;base64"), 2)
        self.assertIn("<style>", aus)

    def test_fremder_server_ist_fehler(self):
        r, _ = self.lauf('<img src="https://images.unsplash.com/photo-1">')
        self.assertEqual(r.returncode, 1)
        self.assertIn("fremder Server", r.stdout)


if __name__ == "__main__":
    unittest.main()
