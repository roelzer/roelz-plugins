"""Bewegung im Abspielen und Szenentreue (Dev-Team 3.80.3, Simon 11.12.2026: „ein Video, das so ruckelt, ist doch kein
Video“ und „du machst auf einmal aus dem Büro einen Holztisch“).
- messen.py meldet Bildsprünge in derselben Szene und Einzelbild-Blitzer als P0, echte Schnitte nicht.
- treue.py legt Freigabe und neue Fassung nebeneinander und markiert Stellen mit anderem Motiv.
- Die Abschluss-Sperre lässt eine Aufwertung einer freigegebenen Fassung nur mit Treue-Urteil durch."""

import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest

import numpy as np

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "video"))
MESSEN = os.path.join(PLUGIN, "scripts", "messen.py")
TREUE = os.path.join(PLUGIN, "scripts", "treue.py")
HOOK = os.path.join(PLUGIN, "hooks", "abschluss.mjs")
STOPP = os.path.join(os.path.dirname(os.path.dirname(PLUGIN)), "fach", "stopp.mjs")  # Stopp-Kette des Plugins
spec = importlib.util.spec_from_file_location("video_messen_b", MESSEN)
messen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(messen)

W, H, FPS = 320, 180, 30


def textur(saat, breite=900, hoehe=420):
    """Weiche Zufallslandschaft: genug Struktur, damit Verschiebungen sichtbar sind."""
    r = np.random.default_rng(saat)
    grob = r.random((hoehe // 60 + 2, breite // 60 + 2)) * 255
    gross = np.kron(grob, np.ones((60, 60)))[:hoehe, :breite]
    k = np.ones(31) / 31
    for achse in (0, 1):
        gross = np.apply_along_axis(lambda z: np.convolve(z, k, mode="same"), achse, gross)
    farbe = np.stack([gross, gross * 0.8 + 30, 255 - gross * 0.6], axis=2)
    return np.clip(farbe, 0, 255).astype(np.uint8)


def schreiben(pfad, bilder):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", pfad],
                         stdin=subprocess.PIPE)
    for b in bilder:
        p.stdin.write(np.ascontiguousarray(b).tobytes())
    p.stdin.close()
    p.wait()


def fahrt(tex, sek, versatz=None, start=0.0):
    """Langsame, gleichmäßige Fahrt (1 px je Bild) über die Textur; versatz(n) -> zusätzlicher Sprung in px."""
    for n in range(int(sek * FPS)):
        x = int(start + n * 1.0 + (versatz(n) if versatz else 0))
        yield tex[100:100 + H, x:x + W]


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg fehlt")
class Bildspruenge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ord = tempfile.mkdtemp()
        cls.tex = textur(1)
        cls.tex2 = textur(7)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.ord)

    def video(self, name, bilder):
        p = os.path.join(self.ord, name)
        schreiben(p, bilder)
        return p

    def test_gleichmaessige_fahrt_ohne_befund(self):
        v = self.video("glatt.mp4", fahrt(self.tex, 8))
        b = messen.bewegung(v)
        self.assertEqual(b["spruenge"], [])
        self.assertEqual(b["blitzer"], [])
        self.assertEqual(messen.bewegung_p0(b), [])

    def test_echter_schnitt_ist_kein_sprung(self):
        bilder = list(fahrt(self.tex, 3)) + list(fahrt(self.tex2, 3))
        b = messen.bewegung(self.video("schnitt.mp4", bilder))
        self.assertEqual(b["spruenge"], [], b)
        self.assertEqual(messen.bewegung_p0(b), [])

    def test_fahrt_springt_an_jedem_stichwort(self):
        # wie die 2.5D-Fahrt vom 11.12.: Ebene wechselt alle 2 s auf eine verschobene Fassung derselben Szene
        v = self.video("stichwort.mp4", fahrt(self.tex, 9, versatz=lambda n: 12 * (n // 60)))
        b = messen.bewegung(v)
        self.assertGreaterEqual(len(b["spruenge"]), 3, b)
        p0 = messen.bewegung_p0(b)
        self.assertTrue(any("Bildsprünge" in x for x in p0), p0)

    def test_einzelner_sprung_nur_hinweis(self):
        v = self.video("einmal.mp4", fahrt(self.tex, 6, versatz=lambda n: 12 if n >= 90 else 0))
        b = messen.bewegung(v)
        self.assertEqual(len(b["spruenge"]), 1, b)
        self.assertEqual(messen.bewegung_p0(b), [])

    def test_einzelbild_blitzer_ist_p0(self):
        v = self.video("blitz.mp4", fahrt(self.tex, 5, versatz=lambda n: 50 if n == 70 else 0))
        b = messen.bewegung(v)
        self.assertEqual(len(b["blitzer"]), 1, b)
        self.assertTrue(any("Blitzer" in x for x in messen.bewegung_p0(b)))

    def test_blitzer_auf_bewegtem_hintergrund(self):
        # Reviewer-Befund: ein eingeblendeter Kasten für ein Bild, während die Fahrt läuft (schnelle Fahrt 4 px/Bild)
        def bilder():
            for n, b in enumerate(fahrt(self.tex, 5)):
                b = np.array(self.tex[100:100 + H, n * 4:n * 4 + W])
                if n == 80:
                    b[40:140, 60:200] = 240
                yield b
        b = messen.bewegung(self.video("blitz-bewegt.mp4", bilder()))
        self.assertEqual(len(b["blitzer"]), 1, b)
        self.assertEqual(b["spruenge"], [], b)

    def test_aufruf_meldet_p0(self):
        v = self.video("aufruf.mp4", fahrt(self.tex, 5, versatz=lambda n: 50 if n == 70 else 0))
        r = subprocess.run(["python3", MESSEN, v], capture_output=True, text=True)
        self.assertIn("Blitzer", r.stdout)
        self.assertEqual(r.returncode, 1)


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg fehlt")
class Treue(unittest.TestCase):
    def setUp(self):
        self.ord = tempfile.mkdtemp()
        tex, tex2 = textur(1), textur(7)
        # Freigabe: Szene A (6 s), Szene B (6 s). Neu (gleich): dieselbe Folge, nur heller (= bessere Ausführung).
        self.frei = os.path.join(self.ord, "frei.mp4")
        schreiben(self.frei, list(fahrt(tex, 6)) + list(fahrt(tex2, 6)))
        self.gleich = os.path.join(self.ord, "gleich.mp4")
        schreiben(self.gleich, [np.clip(b.astype(int) + 25, 0, 255).astype(np.uint8)
                                for b in list(fahrt(tex, 6)) + list(fahrt(tex2, 6))])
        # Neu (anders): Szene B durch ein anderes Motiv ersetzt (Büro -> Holztisch)
        self.anders = os.path.join(self.ord, "anders.mp4")
        schreiben(self.anders, list(fahrt(tex, 6)) + list(fahrt(255 - textur(99)[::-1], 6)))

    def tearDown(self):
        shutil.rmtree(self.ord)

    def blatt(self, neu, ziel):
        r = subprocess.run(["python3", TREUE, "blatt", "--freigabe", self.frei, "--neu", neu, "--ziel", ziel,
                            "--abstand", "2"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return json.load(open(os.path.join(ziel, "treue.json"), encoding="utf-8"))

    def test_gleiche_szenen_nicht_verdaechtig(self):
        j = self.blatt(self.gleich, os.path.join(self.ord, "t1"))
        self.assertEqual(j["verdaechtig"], [])
        self.assertTrue(os.path.exists(os.path.join(self.ord, "t1", "blatt-1.jpg")))
        self.assertIsNone(j["treu"])

    def test_anderes_motiv_verdaechtig_und_urteil_noetig(self):
        ziel = os.path.join(self.ord, "t2")
        j = self.blatt(self.anders, ziel)
        self.assertTrue(j["verdaechtig"])
        self.assertTrue(all(z["t_freigabe"] > 6 for z in j["zeilen"] if z["nr"] in j["verdaechtig"]))
        # Urteil, das verdächtige Zeilen übergeht, wird abgelehnt
        r = subprocess.run(["python3", TREUE, "urteil", "--ziel", ziel, "--abweichend", "keine"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Verdächtige Zeilen ohne Urteil", r.stdout + r.stderr)
        nr = ",".join(str(x) for x in j["verdaechtig"])
        r = subprocess.run(["python3", TREUE, "urteil", "--ziel", ziel, "--abweichend", nr], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertFalse(json.load(open(os.path.join(ziel, "treue.json")))["treu"])

    def test_verdaechtige_zeile_als_gleich_bestaetigt(self):
        ziel = os.path.join(self.ord, "t3")
        j = self.blatt(self.anders, ziel)
        nr = ",".join(str(x) for x in j["verdaechtig"])
        r = subprocess.run(["python3", TREUE, "urteil", "--ziel", ziel, "--abweichend", "keine", "--gleich", nr],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(json.load(open(os.path.join(ziel, "treue.json")))["treu"])


def hook(cwd):
    r = subprocess.run(["node", HOOK], input=json.dumps({"cwd": cwd}), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout) if r.stdout.strip() else None


class SperreTreue(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp()
        self.v = os.path.join(self.ws, "video", "erklaer")
        self.t = int(time.time()) - 3600
        self.datei("FREIGEGEBEN.md", "video: ausgabe/erklaer-1080p.mp4\nquelle: Simon „sieht gut aus, nur besser aufgelöst“\n", 0)
        self.datei("ausgabe/erklaer-1080p.mp4", "", -60)
        self.datei("ausgabe/erklaer-4k.mp4", "", 10)
        self.datei("pruefung/messung.json", "{}", 11)

    def tearDown(self):
        shutil.rmtree(self.ws)

    def datei(self, rel, inhalt, minute):
        p = os.path.join(self.v, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w").write(inhalt)
        os.utime(p, (self.t + minute * 60, self.t + minute * 60))

    def test_aufwertung_ohne_treue_blockt(self):
        r = hook(self.ws)
        self.assertEqual(r["decision"], "block")
        self.assertIn("treue.py", r["reason"])

    def test_sperre_haengt_in_der_stopp_kette(self):
        r = subprocess.run(["node", STOPP], input=json.dumps({"cwd": self.ws}), capture_output=True, text=True)
        self.assertIn("treue.py", r.stdout + r.stderr)

    def test_abweichende_szene_blockt(self):
        self.datei("pruefung/treue/treue.json", json.dumps({"treu": False, "abweichend": [4]}), 12)
        r = hook(self.ws)
        self.assertIn("Zeile 4", r["reason"])

    def test_treue_bestaetigt_frei(self):
        self.datei("pruefung/treue/treue.json", json.dumps({"treu": True, "abweichend": []}), 12)
        self.assertIsNone(hook(self.ws))

    def test_altes_treue_urteil_gilt_nicht_fuer_neue_fassung(self):
        self.datei("pruefung/treue/treue.json", json.dumps({"treu": True, "abweichend": []}), 5)
        self.assertEqual(hook(self.ws)["decision"], "block")

    def test_blatt_ohne_urteil(self):
        self.datei("pruefung/treue/treue.json", json.dumps({"treu": None, "abweichend": None}), 12)
        self.assertIn("Urteil fehlt", hook(self.ws)["reason"])

    def test_freigegebenes_video_selbst_ausgenommen(self):
        os.unlink(os.path.join(self.v, "ausgabe", "erklaer-4k.mp4"))
        self.datei("ausgabe/erklaer-1080p.mp4", "", 10)  # frisch neu kodiert, aber die Freigabe selbst
        self.assertIsNone(hook(self.ws))

    def test_ohne_freigabe_keine_treuepflicht(self):
        os.unlink(os.path.join(self.v, "FREIGEGEBEN.md"))
        self.assertIsNone(hook(self.ws))


if __name__ == "__main__":
    unittest.main()
