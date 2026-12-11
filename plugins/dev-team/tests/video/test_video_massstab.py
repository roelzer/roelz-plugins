"""Tests für scripts/massstab.py (Blindvergleich, Bauweise) und die 3D-Regeln der Abschluss-Sperre (3.79)."""

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "video"))
SKRIPT = os.path.join(PLUGIN, "scripts", "massstab.py")
HOOK = os.path.join(PLUGIN, "hooks", "abschluss.mjs")
STOPP = os.path.join(PLUGIN, "..", "stopp.mjs")  # so hängt die Sperre in hooks.json (über fach-sperren.sh stopp)


def lauf(*args):
    return subprocess.run([sys.executable, SKRIPT] + list(args), capture_output=True, text=True)


def bild(pfad, farbe):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=%s:s=320x180" % farbe,
                    "-frames:v", "1", pfad], check=True)


def stufen_erledigt(v):
    """Stufe 1 und 2 (seit 3.80) vor dem vollen Video in v/ausgabe/ ablegen, mit passender Zeitfolge."""
    os.makedirs(os.path.join(v, "probe"), exist_ok=True)
    voll = min(os.path.getmtime(os.path.join(v, "ausgabe", f)) for f in os.listdir(os.path.join(v, "ausgabe")))
    import struct, zlib
    kopf = struct.pack(">IIBBBBB", 1280, 720, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + kopf + struct.pack(">I", zlib.crc32(b"IHDR" + kopf))
    os.makedirs(os.path.join(v, "probe", "stationen"), exist_ok=True)
    for n in ("s1.png", "s2.png"):
        open(os.path.join(v, "probe", "stationen", n), "wb").write(png + os.urandom(60000))
    for rel, alter, inhalt in (("stilproben/WAHL.md", 40, "Stil A, Empfehlung"), ("probe/probevideo.mp4", 30, ""),
                               ("probe/messung.json", 20, "{}"), ("probe/FREIGABE.md", 10, "quelle: Simon: passt, bau es voll")):
        pf = os.path.join(v, rel)
        open(pf, "w").write(inhalt)
        os.utime(pf, (voll - alter, voll - alter))


def hook(cwd):
    r = subprocess.run(["node", HOOK], input=json.dumps({"cwd": cwd}), capture_output=True, text=True)
    return json.loads(r.stdout) if r.stdout.strip() else None


class Blindvergleich(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.k = os.path.join(self.d, "k"); self.m = os.path.join(self.d, "m"); self.z = os.path.join(self.d, "z")
        os.makedirs(self.k); os.makedirs(self.m)
        for i in range(2):
            bild(os.path.join(self.k, "k%d.png" % i), "red")
            bild(os.path.join(self.m, "m%d.png" % i), "blue")
        r = lauf("blatt", "--kandidat", self.k, "--massstab", self.m, "--ziel", self.z, "--anzahl", "2")
        self.assertEqual(r.returncode, 0, r.stderr)
        # Seite des Kandidaten über die Farbe im Blatt bestimmen (nur im Test)
        px = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(self.z, "blatt.jpg"), "-vf",
                             "crop=1:1:480:270", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        self.kand = "A" if px[0] > px[2] else "B"
        self.mass = "B" if self.kand == "A" else "A"

    def test_blatt_verraet_seite_nicht(self):
        s = json.load(open(os.path.join(self.z, "schluessel.json")))
        self.assertNotIn("kandidat_seite", s)
        self.assertTrue(os.path.getsize(os.path.join(self.z, "blatt.jpg")) > 0)

    def test_kandidat_besser_erreicht(self):
        r = lauf("urteil", "--ziel", self.z, "--besser", self.kand, "--detail", "gleich", "--kontur", self.kand,
                 "--material", "gleich", "--licht", self.mass)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(json.load(open(os.path.join(self.z, "massstab.json")))["erreicht"])

    def test_verliert_bei_detail_nicht_erreicht(self):
        r = lauf("urteil", "--ziel", self.z, "--besser", "gleich", "--detail", self.mass, "--kontur", "gleich",
                 "--material", "gleich", "--licht", "gleich")
        self.assertEqual(r.returncode, 1)
        erg = json.load(open(os.path.join(self.z, "massstab.json")))
        self.assertFalse(erg["erreicht"])
        self.assertEqual(erg["punkte"]["detail"], "massstab")


class Bauweise(unittest.TestCase):
    def schreib(self, text):
        d = tempfile.mkdtemp()
        open(os.path.join(d, "index.html"), "w").write(text)
        return lauf("bauweise", d)

    def test_nackte_grundformen_p0(self):
        r = self.schreib("import * as THREE from 'three'; new THREE.CylinderGeometry(1,1,2); new THREE.BoxGeometry();"
                         " new THREE.MeshBasicMaterial();")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Grundformen", r.stdout)

    def test_geladenes_modell_mit_material_frei(self):
        r = self.schreib("import * as THREE from 'three'; new GLTFLoader().load('speicher.glb');"
                         " new THREE.MeshPhysicalMaterial(); new RoomEnvironment(); new THREE.DirectionalLight();"
                         " new THREE.SpotLight();")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_ohne_3d_frei(self):
        self.assertEqual(self.schreib("<div>Text</div>").returncode, 0)


class AbschlussDreiD(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp()
        self.v = os.path.join(self.ws, "video", "film1")
        for o in ("film", "stilproben", "pruefung", "ausgabe"):
            os.makedirs(os.path.join(self.v, o))
        open(os.path.join(self.v, "film", "index.html"), "w").write("import * as THREE from 'three';")
        open(os.path.join(self.v, "stilproben", "a.png"), "w").close()
        open(os.path.join(self.v, "ausgabe", "film1.mp4"), "w").close()
        time.sleep(1.2)
        open(os.path.join(self.v, "pruefung", "messung_abgabe.json"), "w").close()

    def test_3d_ohne_massstab_blockt(self):
        r = hook(self.ws)
        self.assertEqual(r["decision"], "block")
        self.assertIn("Maßstab", r["reason"])

    def test_ueber_stopp_kette(self):
        r = subprocess.run(["node", STOPP], input=json.dumps({"cwd": self.ws}), capture_output=True, text=True)
        self.assertIn("Maßstab", json.loads(r.stdout)["reason"])

    def test_massstab_nicht_erreicht_blockt(self):
        os.makedirs(os.path.join(self.v, "pruefung", "massstab"))
        json.dump({"erreicht": False}, open(os.path.join(self.v, "pruefung", "massstab", "massstab.json"), "w"))
        self.assertIn("NICHT erreicht", hook(self.ws)["reason"])

    def massstab(self, erreicht=True, seite="A", echt=True):
        import hashlib
        d = os.path.join(self.v, "pruefung", "massstab")
        os.makedirs(d, exist_ok=True)
        salz = "abc"
        summe = hashlib.sha256((salz + ":kandidat=" + (seite if echt else "B")).encode()).hexdigest()
        json.dump({"salz": salz, "pruefsumme": summe}, open(os.path.join(d, "schluessel.json"), "w"))
        json.dump({"erreicht": erreicht, "kandidat_seite": seite}, open(os.path.join(d, "massstab.json"), "w"))

    def test_massstab_erreicht_frei(self):
        self.massstab()
        stufen_erledigt(self.v)
        self.assertIsNone(hook(self.ws))

    def test_handgeschriebenes_urteil_zaehlt_nicht(self):
        self.massstab(echt=False)
        self.assertIn("NICHT erreicht", hook(self.ws)["reason"])

    def test_alter_ordner_ohne_massstab_stoert_nicht(self):
        alt = os.path.join(self.ws, "video", "alt", "film")
        os.makedirs(alt)
        open(os.path.join(alt, "index.html"), "w").write("import * as THREE from 'three';")
        self.massstab()
        stufen_erledigt(self.v)
        self.assertIsNone(hook(self.ws))

    def test_schnitt_ohne_3d_braucht_keine_stilproben(self):
        open(os.path.join(self.v, "film", "index.html"), "w").write("<div>Untertitel</div>")
        os.remove(os.path.join(self.v, "stilproben", "a.png"))
        self.assertIsNone(hook(self.ws))

    def test_kaputter_verweis_bricht_nicht(self):
        os.symlink("/gibt/es/nicht", os.path.join(self.ws, "video", "kaputt"))
        r = subprocess.run(["node", HOOK], input=json.dumps({"cwd": self.ws}), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_film_ohne_stilproben_blockt(self):
        os.remove(os.path.join(self.v, "stilproben", "a.png"))
        self.massstab()
        self.assertIn("Stilproben", hook(self.ws)["reason"])


if __name__ == "__main__":
    unittest.main()
