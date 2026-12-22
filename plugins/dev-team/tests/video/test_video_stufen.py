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

    def png(self, rel, b, h, minute, inhalt=None):
        import struct, zlib
        p = os.path.join(self.v, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        kopf = struct.pack(">IIBBBBB", b, h, 8, 2, 0, 0, 0)
        rest = os.urandom(60000) if inhalt is None else inhalt
        open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + kopf + struct.pack(">I", zlib.crc32(b"IHDR" + kopf)) + rest)
        os.utime(p, (self.t + minute * 60, self.t + minute * 60))

    def probe(self, m=10, gemessen=True, stationen=2, b=1280, h=720):
        for i in range(stationen):
            self.png("probe/stationen/s%d.png" % (i + 1), b, h, m - 1)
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

    def test_probe_ohne_stationsbilder_blockt(self):
        self.wahl()
        self.probe(stationen=0)
        self.assertIn("Probe ohne Stationsbilder", self.grund())

    def test_schnelle_fassung_braucht_nur_stationsbilder(self):
        # 3.90 (Simon, 22.12.2026: „die zeit, des is ja unfassbar“): kein voller Aufbau, also keine Freigabe, kein Maßstab-Blatt
        os.remove(os.path.join(self.v, "pruefung", "massstab", "massstab.json"))
        self.datei("arbeit/umfang.md", "umfang: schnell\n", 1)
        self.voll()
        self.assertIn("Stationsbilder", self.grund())
        for i in range(2):
            self.png("probe/stationen/s%d.png" % i, 1920, 1080, 20)
        self.assertEqual(self.grund(), "")

    def test_kleine_stationsbilder_zaehlen_nicht(self):
        self.wahl()
        self.probe(b=640, h=360)
        self.assertIn("Probe ohne Stationsbilder", self.grund())

    def test_nur_kopf_zaehlt_nicht(self):
        self.wahl()
        self.probe(stationen=0)
        self.png("probe/stationen/a.png", 1280, 720, 9, inhalt=b"")
        self.png("probe/stationen/b.png", 1280, 720, 9, inhalt=b"x")
        self.assertIn("Probe ohne Stationsbilder", self.grund())

    def test_doppelte_bilder_zaehlen_einmal(self):
        self.wahl()
        self.probe(stationen=0)
        gleich = os.urandom(60000)
        self.png("probe/stationen/a.png", 1280, 720, 9, inhalt=gleich)
        self.png("probe/stationen/b.png", 1280, 720, 9, inhalt=gleich)
        self.assertIn("Probe ohne Stationsbilder", self.grund())

    def test_grenze_1279_zaehlt_nicht(self):
        self.wahl()
        self.probe(b=1279, h=720)
        self.assertIn("Probe ohne Stationsbilder", self.grund())

    def test_kaputtes_png_bricht_nicht(self):
        self.wahl()
        self.probe()
        open(os.path.join(self.v, "probe", "stationen", "kaputt.png"), "wb").write(b"\x89PN")
        self.assertNotIn("Probe ohne Stationsbilder", self.grund())

    def test_meldung_verlangt_keine_platzhalter(self):
        self.wahl()
        self.voll()
        g = self.grund()
        self.assertIn("Stilbild-Qualität", g)
        self.assertNotIn("einfache Formen statt", g)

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

    def lade_ph(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("polyhaven", os.path.join(PLUGIN, "scripts", "polyhaven.py"))
        ph = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ph)
        return ph

    def test_polyhaven_kein_pfad_ausserhalb(self):
        ph = self.lade_ph()
        z = tempfile.mkdtemp()
        for boese in ("../../.bashrc", "/etc/cron.d/x", "textures/../../x"):
            with self.assertRaises(SystemExit):
                ph.sicher(z, boese)
        self.assertTrue(ph.sicher(z, "textures/t.jpg").startswith(os.path.realpath(z)))

    def test_polyhaven_textur_ohne_karten_bricht_ab_ohne_lizenzzeile(self):
        ph = self.lade_ph()
        karten = {k: {"1k": {"jpg": {"url": "https://dl.polyhaven.org/t/%s_1k.jpg" % k, "md5": "a"}}}
                  for k in ("Diffuse", "Rough", "nor_gl")}
        self.assertEqual(len(ph.dateien_textur(karten, "2k")), 3)
        z = tempfile.mkdtemp()
        liz = os.path.join(z, "LIZENZEN.md")
        ph.hole_json = lambda url: {"gltf": {}}               # Modell-Kennung statt Textur
        with self.assertRaises(SystemExit):
            ph.main(["textur", "sofa_01", "--ziel", z, "--lizenzen", liz])
        self.assertFalse(os.path.exists(liz))

    def test_polyhaven_ohne_pruefsumme_bricht_ab(self):
        ph = self.lade_ph()
        with self.assertRaises(SystemExit):
            ph.lade("https://dl.polyhaven.org/x.jpg", os.path.join(tempfile.mkdtemp(), "x.jpg"), None)

    def test_blender_nimmt_keinen_beliebigen_code(self):
        sh = os.path.join(PLUGIN, "scripts", "blender.sh")
        umg = tempfile.mkdtemp()
        os.makedirs(os.path.join(umg, "bin"))
        # Attrappe statt echter Umgebung: python meldet bpy 5.3.1 und gibt Argumente aus
        attrappe = os.path.join(umg, "bin", "python")
        open(attrappe, "w").write("#!/bin/sh\ncase \"$1\" in -c) exit 0;; esac\necho LIEF \"$@\"\n")
        os.chmod(attrappe, 0o755)
        env = dict(os.environ, BPY_UMGEBUNG=umg)
        for args in (["-c", "print(1)"], ["-m", "http.server"], [os.path.join(tempfile.mkdtemp(), "x.py")]):
            r = subprocess.run(["bash", sh] + args, capture_output=True, text=True, env=env)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertNotIn("LIEF", r.stdout)
        v = os.path.join(tempfile.mkdtemp(), "video", "film", "arbeit")
        os.makedirs(v)
        open(os.path.join(v, "szene.py"), "w").write("")
        r = subprocess.run(["bash", sh, os.path.join(v, "szene.py"), "--", "A"], capture_output=True, text=True, env=env)
        self.assertIn("LIEF", r.stdout)

    def test_mensch_paket_gepinnt_und_sicher_entpackt(self):
        import importlib.util, zipfile
        spec = importlib.util.spec_from_file_location("mensch", os.path.join(PLUGIN, "scripts", "mensch.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)  # ohne Blender ladbar: bpy erst in den Funktionen
        self.assertRegex(m.MPFB_SHA, "^[0-9a-f]{64}$")
        self.assertRegex(m.DATEN_SHA, "^[0-9a-f]{64}$")
        z = os.path.join(tempfile.mkdtemp(), "b.zip")
        with zipfile.ZipFile(z, "w") as zz:
            zz.writestr("../../boese.txt", "x")
        with self.assertRaises(SystemExit):
            m._entpacke_sicher(z, tempfile.mkdtemp())

    def test_arme_nie_im_rumpf(self):
        # Lektion 11.12.2026: Oberarme wurden in den Körper gedreht, die Figuren hatten scheinbar keine Arme.
        import importlib.util
        spec = importlib.util.spec_from_file_location("mensch", os.path.join(PLUGIN, "scripts", "mensch.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        for sx in (0.18, -0.18):                              # linke und rechte Schulter
            schulter = (sx, 0.0, 1.45)
            aussen = 1 if sx > 0 else -1
            self.assertIsNone(m.ellbogen_fehler(schulter, (sx - aussen * 0.05, 0.0, 1.2)))   # im Rumpf
            self.assertIsNone(m.ellbogen_fehler(schulter, (sx + aussen * 0.2, 0.0, 1.5)))    # über der Schulter
            gut = m.ellbogen_fehler(schulter, (sx + aussen * 0.035, 0.0, 1.17))             # hängt seitlich
            schraeg = m.ellbogen_fehler(schulter, (sx + aussen * 0.2, 0.0, 1.25))           # A-Haltung
            vorn = m.ellbogen_fehler(schulter, (sx + aussen * 0.035, -0.2, 1.25))           # nach vorn gestreckt
            self.assertLess(gut, schraeg)
            self.assertLess(gut, vorn)

    def test_bewegung_klips_gepinnt_und_geprueft(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("bewegung", os.path.join(PLUGIN, "scripts", "bewegung.py"))
        b = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(b)  # ohne Blender ladbar
        for name, (datei, sha, start, _) in b.KLIPS.items():
            self.assertRegex(sha, "^[0-9a-f]{64}$", name)
            self.assertTrue(datei.endswith(".bvh"))
        cmu = {"LowerBack", "Spine", "Spine1", "Neck", "Head", "Head~tail"} | {
            s + t for s in ("Left", "Right") for t in ("UpLeg", "Leg", "Foot", "ToeBase", "Arm", "ForeArm", "Hand", "FingerBase")}
        for ziel, a, e in b.ZUORDNUNG:
            self.assertIn(a, cmu); self.assertIn(e, cmu)
        b.CACHE = tempfile.mkdtemp()
        class Antwort:
            def __enter__(s): return s
            def __exit__(s, *a): return False
            def read(s): return b"HIERARCHY falsch"
        from unittest import mock
        with mock.patch.object(b.urllib.request, "urlopen", lambda *a, **k: Antwort()):
            with self.assertRaises(SystemExit):
                b.lade("erklaeren_ruhig")
        with self.assertRaises(SystemExit):
            b.lizenz(os.path.join(b.CACHE, "L.md"), "/eigene/datei.bvh")
        self.assertEqual(os.listdir(b.CACHE), [])
        bvh = os.path.join(b.CACHE, "x.bvh")
        open(bvh, "w").write("HIERARCHY\nMOTION\nFrames: 2\nFrame Time: .0083333\n")
        self.assertAlmostEqual(b.bild_rate(bvh), 120.0, places=0)

    def test_blender_version_gepinnt(self):
        text = open(os.path.join(PLUGIN, "scripts", "blender.sh")).read()
        self.assertIn('VERSION="5.3.1"', text)
        self.assertIn('"bpy==$VERSION"', text)


if __name__ == "__main__":
    unittest.main()
