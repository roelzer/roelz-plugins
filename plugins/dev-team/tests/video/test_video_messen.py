"""Tests für die strengere Selbstprüfung in fach/video/scripts/messen.py: Plattform, Seitenverhältnis, Mindestauflösung,
Pixelformat/Codec und Untertitel nach dem Filmende."""

import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest

PFAD = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "video", "scripts", "messen.py"))
spec = importlib.util.spec_from_file_location("video_messen", PFAD)
messen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(messen)


def m(b, h, pix="yuv420p", codec="h264"):
    return {"breite": b, "hoehe": h, "pixelformat": pix, "codec": codec}


class Technik(unittest.TestCase):
    def test_reel(self):
        self.assertEqual(messen.technik(m(1080, 1920), "reel"), [])
        self.assertTrue(any("passt nicht" in x for x in messen.technik(m(1920, 1080), "reel")))
        self.assertTrue(any("zu klein" in x for x in messen.technik(m(720, 1280), "reel")))

    def test_linkedin_mehrere_formate(self):
        for b, h in ((1080, 1080), (1080, 1350), (1080, 1920), (1920, 1080)):
            self.assertEqual(messen.technik(m(b, h), "linkedin"), [], (b, h))
        self.assertTrue(messen.technik(m(1440, 1080), "linkedin"))  # 4:3

    def test_format_schlaegt_plattform(self):
        self.assertTrue(messen.technik(m(1080, 1080), "linkedin", "4:5"))
        self.assertEqual(messen.technik(m(1080, 1350), None, "4:5"), [])

    def test_ohne_plattform_keine_mindestaufloesung(self):
        self.assertEqual(messen.technik(m(640, 360), None, "16:9"), [])

    def test_schnitt_kleine_aufloesung_nur_hinweis(self):
        h = []
        self.assertEqual(messen.technik(m(1280, 720), "youtube", None, h), [])
        self.assertIn("nicht hochskalieren", h[0])

    def test_pixelformat_und_codec(self):
        self.assertTrue(any("yuv420p" in x for x in messen.technik(m(1920, 1080, pix="yuv444p"), "youtube")))
        self.assertTrue(any("H.264" in x for x in messen.technik(m(1920, 1080, codec="vp9"), "website")))


class Untertitel(unittest.TestCase):
    def test_block_nach_filmende(self):
        with tempfile.NamedTemporaryFile("w", suffix=".srt", delete=False, encoding="utf-8") as d:
            d.write("1\n00:00:01,000 --> 00:00:02,500\nHallo\n\n2\n00:00:20,000 --> 00:00:21,500\nZu spät\n")
        b = messen.untertitel(d.name, filmdauer=15.0)["befunde"]
        os.unlink(d.name)
        self.assertEqual(len(b), 1)
        self.assertIn("Block 2", b[0])


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg fehlt")
class Aufruf(unittest.TestCase):
    def test_kleines_querformat_als_reel_ist_p0(self):
        t = tempfile.mkdtemp()
        v = os.path.join(t, "v.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25", "-t", "2",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", v], check=True)
        r = subprocess.run(["python3", PFAD, v, "--plattform", "reel"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("passt nicht zu 9:16", r.stdout)
        self.assertIn("zu klein für reel", r.stdout)
        self.assertIn("Untertitel", r.stdout)
        shutil.rmtree(t)


if __name__ == "__main__":
    unittest.main()
