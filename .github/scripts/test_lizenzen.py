"""Tests der Lizenzprüfung."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lizenzen  # noqa: E402

FREMD = "/*\n * Bibliothek\n */\n" + "x = 1;\n" * 40 + "// Teile übernommen, © 2024 Jemand, MIT\n"


def pruefen(dateien):
    return lizenzen.fremde_ohne_hinweis(sorted(dateien), lesen=lambda p: dateien[p])


class Lizenzangabe(unittest.TestCase):
    def test_jedes_plugin_braucht_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, daten in (("mit", {"name": "mit", "license": "MIT"}), ("ohne", {"name": "ohne"}),
                                ("leer", {"name": "leer", "license": " "})):
                os.makedirs(os.path.join(tmp, "plugins", name, ".claude-plugin"))
                with open(os.path.join(tmp, "plugins", name, ".claude-plugin", "plugin.json"), "w") as f:
                    json.dump(daten, f)
            fehler = lizenzen.lizenzangaben(tmp)
            self.assertEqual(len(fehler), 2)
            self.assertTrue(any("plugins/ohne/" in f for f in fehler))
            self.assertTrue(any("plugins/leer/" in f for f in fehler))


class FremdeDateien(unittest.TestCase):
    def test_vermerk_ohne_lizenzdatei_ist_befund(self):
        self.assertEqual(len(pruefen({"plugins/a/skills/x/SKILL.md": FREMD.encode()})), 1)

    def test_lizenzdatei_daneben_reicht(self):
        self.assertEqual(pruefen({"plugins/a/skills/x/SKILL.md": FREMD.encode(),
                                  "plugins/a/skills/x/LIZENZEN.md": b"MIT ..."}), [])

    def test_lizenzdatei_in_anderem_ordner_reicht_nicht(self):
        self.assertEqual(len(pruefen({"plugins/a/skills/x/SKILL.md": FREMD.encode(),
                                      "plugins/a/LIZENZEN.md": b"MIT ..."})), 1)

    def test_hinweis_im_kopf_oder_als_license_block(self):
        self.assertEqual(pruefen({"a/lib.js": b"/* Copyright 2020 X, MIT License */\nvar a;"}), [])
        self.assertEqual(pruefen({"a/app.js": b"x\n" * 100 + b"/** @license Copyright 2010-2026 three.js */"}), [])

    def test_schriften_und_vendor_brauchen_lizenz(self):
        self.assertEqual(len(pruefen({"site/fonts/a.woff2": b"\0\1"})), 1)
        self.assertEqual(pruefen({"site/fonts/a.woff2": b"\0\1", "site/fonts/OFL.txt": b"SIL"}), [])
        self.assertEqual(len(pruefen({"site/vendor/jsm/x/Loader.js": b"import a"})), 1)
        self.assertEqual(pruefen({"site/vendor/jsm/x/Loader.js": b"import a", "site/vendor/LICENSE-three.txt": b"MIT"}), [])

    def test_eigene_dateien_ohne_vermerk_sind_frei(self):
        self.assertEqual(pruefen({"plugins/a/skript.py": b"print('hallo')", "plugins/a/bild.png": b"\x89PNG\0"}), [])

    def test_ausnahme_mit_grund(self):
        self.assertTrue(all(len(g) > 10 for g in lizenzen.AUSNAHMEN.values()))
        self.assertEqual(pruefen({"plugins/dev-team/fach/website/wissen/recht.md": "„© OpenStreetMap-Mitwirkende“".encode()}), [])


if __name__ == "__main__":
    unittest.main()
