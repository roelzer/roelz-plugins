"""Drei Stufen je 3D-Video (Dev-Team 3.80, Simon 11.12.2026): Stil → Probevideo mit Stimme → voller Aufbau.
Die Abschluss-Sperre (fach/video/hooks/abschluss.mjs) lässt keine Stufe ohne die vorige durch."""
import hashlib
import json
import os
import subprocess
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "video"))
DEVTEAM = os.path.dirname(os.path.dirname(PLUGIN))
HOOK = os.path.join(PLUGIN, "hooks", "abschluss.mjs")
STOPP = os.path.join(DEVTEAM, "fach", "stopp.mjs")  # Stopp-Kette, über die die Sperre im Plugin hängt


def hook(cwd):
    r = subprocess.run(["node", HOOK], input=json.dumps({"cwd": cwd}), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else None


class Stufen(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp()
        self.v = os.path.join(self.ws, "video", "erklaer")
        self.t = int(time.time()) - 3600
        os.makedirs(os.path.join(self.v, "arbeit"))
        self.datei("arbeit/szene.py", "import bpy\n", 0)
        self.datei("stilproben/a.png", "", 1)
        # Maßstab erreicht, damit nur die Stufen geprüft werden
        salz = "s"
        self.datei("pruefung/massstab/schluessel.json", json.dumps(
            {"salz": salz, "pruefsumme": hashlib.sha256((salz + ":kandidat=A").encode()).hexdigest()}), 2)
        self.datei("pruefung/massstab/massstab.json", json.dumps({"erreicht": True, "kandidat_seite": "A"}), 3)

    def datei(self, rel, inhalt, minute):
        p = os.path.join(self.v, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(inhalt)
        os.utime(p, (self.t + minute * 60, self.t + minute * 60))

    def wahl(self, m=5):
        self.datei("stilproben/WAHL.md", "Stil A – Empfehlung, weil Hausfarben", m)

    def probe(self, m=10, gemessen=True):
        self.datei("probe/probevideo.mp4", "", m)
        if gemessen:
            self.datei("probe/messung.json", "{}", m + 1)

    def voll(self, m=30):
        self.datei("ausgabe/erklaer.mp4", "", m)
        self.datei("pruefung/messung_abgabe.json", "{}", m + 1)

    def grund(self):
        r = hook(self.ws)
        return r["reason"] if r else ""

    def test_probe_ohne_stilwahl_blockt(self):
        self.probe()
        self.assertIn("Stufe 1 fehlt", self.grund())

    def test_probe_nach_stilwahl_frei(self):
        self.wahl()
        self.probe()
        self.assertNotIn("Video-Stufen", self.grund())

    def test_voll_ohne_probe_blockt(self):
        self.wahl()
        self.voll()
        self.assertIn("Stufe 2 fehlt", self.grund())

    def test_ungemessene_probe_blockt(self):
        self.wahl()
        self.probe(gemessen=False)
        self.voll()
        self.assertIn("Probevideo ist nicht gemessen", self.grund())

    def test_voll_ohne_freigabe_blockt(self):
        self.wahl()
        self.probe()
        self.voll()
        self.assertIn("Stufe 3 ohne Freigabe", self.grund())

    def test_freigabe_ohne_quelle_blockt(self):
        self.wahl()
        self.probe()
        self.datei("probe/FREIGABE.md", "ok", 20)
        self.voll()
        self.assertIn("Stufe 3 ohne Freigabe", self.grund())

    def test_voll_vor_freigabe_blockt(self):
        self.wahl()
        self.probe()
        self.voll(15)
        self.datei("probe/FREIGABE.md", "quelle: Simon: passt, bau es voll", 20)
        self.assertIn("älter als die Freigabe", self.grund())

    def test_alle_stufen_in_reihenfolge_frei(self):
        self.wahl()
        self.probe()
        self.datei("probe/FREIGABE.md", "quelle: Simon: passt, bau es voll", 20)
        self.voll()
        self.assertIsNone(hook(self.ws))

    def test_ueber_stopp_kette(self):
        self.wahl()
        self.voll()
        r = subprocess.run(["node", STOPP], input=json.dumps({"cwd": self.ws}), capture_output=True, text=True)
        self.assertIn("Stufe 2 fehlt", json.loads(r.stdout)["reason"])

    def test_ohne_3d_keine_stufenpflicht(self):
        os.remove(os.path.join(self.v, "arbeit", "szene.py"))
        self.voll()
        self.assertNotIn("Video-Stufen", self.grund())


class FreieWerkzeuge(unittest.TestCase):
    def test_blender_skript_in_projektvorlage_erlaubt(self):
        d = json.load(open(os.path.join(DEVTEAM, "vorlagen", "projekt-settings.json")))
        self.assertIn("Bash(bash */fach/video/scripts/blender.sh*)", d["permissions"]["allow"])
        self.assertTrue(os.access(os.path.join(PLUGIN, "scripts", "blender.sh"), os.X_OK))

    def test_polyhaven_waehlt_gltf_mit_texturen(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("polyhaven", os.path.join(PLUGIN, "scripts", "polyhaven.py"))
        ph = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ph)
        info = {"gltf": {"1k": {"gltf": {"url": "https://dl.polyhaven.org/x/m_1k.gltf", "md5": "a",
                                         "include": {"textures/t.jpg": {"url": "https://dl.polyhaven.org/x/t.jpg", "md5": "b"}}}}}}
        aufl, liste = ph.dateien_modell(info, "2k")  # 2k fehlt → kleinste vorhandene
        self.assertEqual(aufl, "1k")
        self.assertEqual([r for r, _, _ in liste], ["m_1k.gltf", "textures/t.jpg"])

    def test_blender_version_gepinnt(self):
        text = open(os.path.join(PLUGIN, "scripts", "blender.sh")).read()
        self.assertIn('VERSION="5.3.1"', text)
        self.assertIn('"bpy==$VERSION"', text)


if __name__ == "__main__":
    unittest.main()
