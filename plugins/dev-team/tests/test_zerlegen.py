"""Tests für skills/zerlegen/asar.py: liest app.asar ohne npm, lehnt Pfade außerhalb des Zielordners ab.

Ausführen:
    python3 -m pytest -q plugins/dev-team/tests/test_zerlegen.py
"""

import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "skills", "zerlegen", "asar.py")


def baue_asar(pfad, dateien, roh_baum=None):
    """Schreibt ein asar-Archiv im Electron-Format (Pickle-Kopf + JSON + Daten)."""
    baum, daten = {"files": {}}, b""
    for name, inhalt in dateien.items():
        knoten = baum
        teile = name.split("/")
        for t in teile[:-1]:
            knoten = knoten["files"].setdefault(t, {"files": {}})
        knoten["files"][teile[-1]] = {"size": len(inhalt), "offset": str(len(daten))}
        daten += inhalt
    kopf = json.dumps(roh_baum or baum).encode()
    roh = struct.pack("<I", len(kopf)) + kopf + b"\0" * ((4 - len(kopf) % 4) % 4)
    pickle = struct.pack("<I", len(roh)) + roh
    with open(pfad, "wb") as f:
        f.write(struct.pack("<II", 4, len(pickle)) + pickle + daten)


def lauf(*args):
    return subprocess.run([sys.executable, "-I", SKRIPT, *args], capture_output=True, text=True)


class AsarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.asar = os.path.join(self.tmp.name, "app.asar")
        baue_asar(self.asar, {
            "package.json": b'{"main":".webpack/main/index.js"}',
            ".webpack/main/index.js": b's.handle("kasse:v2",x);const u="https://beispiel.net/v3";',
            "bild.png": b"\x89PNG\0\0\0binaer",
        })

    def tearDown(self):
        self.tmp.cleanup()

    def test_list_zeigt_versteckte_ordner(self):
        r = lauf("list", self.asar)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(".webpack/main/index.js", r.stdout)

    def test_grep_findet_ausschnitt_mit_fundstelle_ohne_binaerdateien(self):
        r = lauf("grep", self.asar, r"https?://[^\"]+", "5")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(".webpack/main/index.js:1:", r.stdout)
        self.assertIn("https://beispiel.net/v3", r.stdout)
        self.assertNotIn("bild.png", lauf("grep", self.asar, "PNG").stdout)

    def test_dump_kuerzt_auf_grenze(self):
        r = lauf("dump", self.asar, "10")
        self.assertIn("gekürzt", r.stdout)
        self.assertNotIn("beispiel.net", r.stdout)

    def test_extract_schreibt_gleiche_bytes(self):
        ziel = os.path.join(self.tmp.name, "x")
        r = lauf("extract", self.asar, ziel)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(ziel, ".webpack", "main", "index.js"), "rb") as f:
            self.assertIn(b"kasse:v2", f.read())

    def test_extract_lehnt_pfad_ausserhalb_ab(self):
        boese = os.path.join(self.tmp.name, "boese.asar")
        baue_asar(boese, {"x": b"X"}, roh_baum={"files": {"..": {"files": {"raus.txt": {"size": 1, "offset": "0"}}}}})
        ziel = os.path.join(self.tmp.name, "ziel")
        os.makedirs(ziel)
        r = lauf("extract", boese, ziel)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unsicherer Pfad", r.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, "raus.txt")))

    def test_falsche_aufrufe_zeigen_hilfe(self):
        self.assertNotEqual(lauf("grep", self.asar).returncode, 0)
        self.assertNotEqual(lauf("extract", self.asar).returncode, 0)


if __name__ == "__main__":
    unittest.main()
