"""Tests für scripts/szenenbild.py und den Szenenbild-Weg (Simon, 17.12.2026: Gemini macht das Hintergrundbild,
die Oberfläche baut das Team selbst darüber). Ohne Netz, mit Attrappe statt urlopen."""

import base64
import importlib.util
import io
import json
import os
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
spec = importlib.util.spec_from_file_location("szenenbild", os.path.join(PLUGIN, "scripts", "szenenbild.py"))
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)

PNG = b"\x89PNG\r\n\x1a\nattrappe"
GESPERRT = ('{"error":{"code":429,"message":"Quota exceeded for metric: '
            'generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 0"}}')


class Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def bild():
    teil = {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(PNG).decode()}}
    return Antwort(json.dumps({"candidates": [{"content": {"parts": [{"text": "hier"}, teil]}}]}).encode())


def fehler(code, koerper=""):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(koerper.encode()))


class Attrappe:
    def __init__(self, *antworten):
        self.antworten, self.anfragen = list(antworten), []

    def __call__(self, req, timeout=None):
        self.anfragen.append(req)
        a = self.antworten.pop(0)
        if isinstance(a, Exception):
            raise a
        return a


def lauf(argv, oeffnen):
    aus, err = io.StringIO(), io.StringIO()
    with redirect_stdout(aus), redirect_stderr(err):
        code = sb.main(argv, oeffnen)
    return code, aus.getvalue(), err.getvalue()


class SzenenbildTest(unittest.TestCase):
    def setUp(self):
        self.ordner = tempfile.mkdtemp()
        self.ziel = os.path.join(self.ordner, "bilder", "szene")

    def test_zwei_varianten_mit_quelle(self):
        att = Attrappe(bild(), bild())
        code, aus, _ = lauf(["--text", "Kesselhaus", "--ausgabe", self.ziel, "--anzahl", "2"], att)
        self.assertEqual(code, 0)
        for i in (1, 2):
            with open(f"{self.ziel}-{i}.png", "rb") as f:
                self.assertEqual(f.read(), PNG)
        quellen = open(os.path.join(self.ordner, "bilder", "QUELLEN.md"), encoding="utf-8").read()
        self.assertEqual(quellen.count("KI-erzeugt (Gemini"), 2)
        rumpf = json.loads(att.anfragen[0].data)
        self.assertEqual(rumpf["generationConfig"]["imageConfig"]["aspectRatio"], "16:9")
        self.assertIn("keine Logos", rumpf["contents"][0]["parts"][0]["text"])

    def test_kostenlose_stufe_ohne_bilder_meldet_weg_2(self):
        att = Attrappe(*[fehler(429, GESPERRT) for _ in sb.MODELLE])
        code, _, err = lauf(["--text", "Kesselhaus", "--ausgabe", self.ziel, "--anzahl", "1"], att)
        self.assertEqual(code, 3)
        self.assertIn("0 Bilder", err)
        self.assertIn("Weg 2", err)
        self.assertFalse(os.path.exists(f"{self.ziel}-1.png"))

    def test_naechstes_modell_bei_ueberlast(self):
        att = Attrappe(fehler(503), bild())
        code, aus, _ = lauf(["--text", "Halle", "--ausgabe", self.ziel, "--anzahl", "1"], att)
        self.assertEqual(code, 0)
        self.assertIn(sb.MODELLE[1], aus)

    def test_kaputter_aufruf(self):
        self.assertEqual(lauf(["--text", "x", "--ausgabe", self.ziel, "--anzahl", "9"], Attrappe())[0], 2)
        self.assertEqual(lauf(["--text", "x", "--ausgabe", self.ziel, "--vorlage", "/fehlt.jpg"], Attrappe())[0], 2)
        self.assertEqual(lauf(["--text", "x", "--ausgabe", self.ziel, "--anzahl", "1"], Attrappe(fehler(400)))[0], 2)

    def test_vorlage_geht_mit(self):
        foto = os.path.join(self.ordner, "foto.jpg")
        with open(foto, "wb") as f:
            f.write(b"\xff\xd8jpeg")
        att = Attrappe(bild())
        self.assertEqual(lauf(["--text", "umbauen", "--ausgabe", self.ziel, "--anzahl", "1", "--vorlage", foto], att)[0], 0)
        teile = json.loads(att.anfragen[0].data)["contents"][0]["parts"]
        self.assertEqual(teile[1]["inlineData"]["mimeType"], "image/jpeg")

    def test_netzfehler_und_leere_antwort_melden_exit_3(self):
        leer = Antwort(json.dumps({"candidates": [{"content": {"parts": [{"text": "nein"}]}}]}).encode())
        att = Attrappe(ConnectionResetError("weg"), urllib.error.URLError("dns"), leer)
        self.assertEqual(lauf(["--text", "Halle", "--ausgabe", self.ziel, "--anzahl", "1"], att)[0], 3)

    def test_teilergebnis_wird_genannt(self):
        att = Attrappe(bild(), *[fehler(503) for _ in sb.MODELLE])
        code, _, err = lauf(["--text", "Halle", "--ausgabe", self.ziel, "--anzahl", "2"], att)
        self.assertEqual(code, 3)
        self.assertIn("Schon erzeugt: szene-1.png", err)

    def test_hilfe_ist_kein_fehler(self):
        self.assertEqual(lauf(["--help"], Attrappe())[0], 0)

    def test_kein_schluessel_im_code(self):
        text = open(os.path.join(PLUGIN, "scripts", "szenenbild.py"), encoding="utf-8").read()
        self.assertNotRegex(text, r"AIza[0-9A-Za-z_-]{20,}")


class VerdrahtungTest(unittest.TestCase):
    def lies(self, *teile):
        return open(os.path.join(PLUGIN, *teile), encoding="utf-8").read()

    def test_weg_steht_ueberall(self):
        for teile in (("agents", "designer.md"), ("wissen", "oberflaeche.md"),
                      ("skills", "video", "SKILL.md"), ("fach", "website", "wissen", "bilder.md")):
            self.assertIn("szenenbild", self.lies(*teile).lower(), teile)

    def test_regeln_im_wissen(self):
        w = self.lies("wissen", "szenenbilder.md")
        for pflicht in ("kein Text, keine Schrift, keine Logos", "Simon zuerst zeigen", "QUELLEN.md",
                        "nie ohne Simons Wort", "Gemini-App im eingebauten Browser"):
            self.assertIn(pflicht, w)

    def test_ci_bleibt_ohne_bild_ki(self):
        self.assertNotIn("szenenbild", self.lies("skills", "ci", "SKILL.md").lower())


if __name__ == "__main__":
    unittest.main()
