"""Tests für fach/video/scripts/ansehen.py (Gemini-Blick) – ohne Netz, mit Attrappe statt urlopen.

Geprüft: Anfrage (Endpunkt, Platzhalter statt Schlüssel, Video als data-URL), Lesen der Antwort, Weiterschalten bei
erschöpften Modellen, klare Meldung ohne Schlüssel/Verbindung (Exit 3), Messung schlägt Modell bei Länge/Auflösung.
"""

import base64
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stdout
from unittest import mock

PFAD = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "video", "scripts", "ansehen.py"))
spec = importlib.util.spec_from_file_location("ansehen", PFAD)
ansehen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ansehen)

FAKTEN = {"dauer_s": 15.0, "breite": 1080, "hoehe": 1920, "fps": 30.0, "ton": True, "untertitelspur": False,
          "bytes": 1000}
GUT = {"pruefliste": {p: {"urteil": "ok", "befund": ""} for p in ansehen.PUNKTE}, "gesamt": "passt",
       "wirkt_wie_ki": "nein"}


class Antwort:
    def __init__(self, inhalt):
        self.inhalt = inhalt

    def read(self):
        return json.dumps({"choices": [{"message": {"content": self.inhalt}}]}).encode()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def http_fehler(code):
    return urllib.error.HTTPError(ansehen.GEMINI, code, "x", {}, io.BytesIO(b"{}"))


class Attrappe:
    """Spielt eine Folge von Antworten bzw. Fehlern ab und merkt sich die Anfragen."""

    def __init__(self, *folge):
        self.folge, self.anfragen = list(folge), []

    def __call__(self, req, timeout=None):
        self.anfragen.append(req)
        x = self.folge.pop(0)
        if isinstance(x, Exception):
            raise x
        return Antwort(x)


class Anfrage(unittest.TestCase):
    def test_endpunkt_platzhalter_und_video(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GEMINI_API_KEY", None)
            url, kopf, koerper = ansehen.anfrage(b"VIDEO", "Reel 15 s", FAKTEN, "", "gemini-3.5-flash")
        self.assertEqual(url, "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
        self.assertEqual(kopf["Authorization"], "Bearer platzhalter")
        teile = koerper["messages"][0]["content"]
        self.assertIn("Reel 15 s", teile[0]["text"])
        self.assertIn('"dauer_s": 15.0', teile[0]["text"])
        self.assertEqual(teile[1]["image_url"]["url"], "data:video/mp4;base64," + base64.b64encode(b"VIDEO").decode())
        self.assertNotIn("bytes", teile[0]["text"])

    def test_kein_schluessel_im_quelltext(self):
        text = open(PFAD, encoding="utf-8").read()
        self.assertNotRegex(text, r"AIza[0-9A-Za-z_-]{20,}")


class Lesen(unittest.TestCase):
    def test_json_mit_zaun_und_unbekanntem_urteil(self):
        roh = '```json\n{"pruefliste": {"bild": {"urteil": "Mangel", "befund": "[00:03] unscharf"}, ' \
              '"ton": {"urteil": "super"}}, "gesamt": "geht"}\n```'
        e = ansehen.antwort_lesen(roh)
        self.assertEqual(e["pruefliste"]["bild"], {"urteil": "mangel", "befund": "[00:03] unscharf"})
        self.assertEqual(e["pruefliste"]["ton"]["urteil"], "nicht_beurteilbar")
        self.assertEqual(e["pruefliste"]["untertitel"]["urteil"], "nicht_beurteilbar")
        self.assertEqual(set(e["pruefliste"]), set(ansehen.PUNKTE))

    def test_ohne_json(self):
        with self.assertRaises(ValueError):
            ansehen.antwort_lesen("Ich kann das Video nicht sehen.")


class Fragen(unittest.TestCase):
    def test_weiter_bei_erschoepft_und_unlesbar(self):
        a = Attrappe(http_fehler(429), "kein json", json.dumps(GUT))
        e = ansehen.fragen(b"V", "x", FAKTEN, "", ["m1", "m2", "m3"], a)
        self.assertEqual(e["modell"], "m3")
        self.assertEqual(len(e["versuche"]), 2)
        self.assertEqual([json.loads(r.data)["model"] for r in a.anfragen], ["m1", "m2", "m3"])

    def test_ohne_schluessel_kein_zugang(self):
        with self.assertRaises(ansehen.KeinZugang) as k:
            ansehen.fragen(b"V", "x", FAKTEN, "", ["m1", "m2"], Attrappe(http_fehler(403)))
        self.assertIn("Schlüssel", str(k.exception))

    def test_ohne_netz_kein_zugang(self):
        with self.assertRaises(ansehen.KeinZugang):
            ansehen.fragen(b"V", "x", FAKTEN, "", ["m1"], Attrappe(urllib.error.URLError("Proxy weg")))

    def test_alle_erschoepft(self):
        with self.assertRaises(ansehen.KeinZugang) as k:
            ansehen.fragen(b"V", "x", FAKTEN, "", ["m1", "m2"], Attrappe(http_fehler(429), http_fehler(503)))
        self.assertIn("erschöpft", str(k.exception))


class Messurteile(unittest.TestCase):
    def test_grenzen(self):
        self.assertEqual(ansehen.messurteile(FAKTEN, "9:16", 15.5)["laenge"]["urteil"], "ok")
        self.assertEqual(ansehen.messurteile(FAKTEN, "9:16", 14.4)["laenge"]["urteil"], "mangel")
        self.assertEqual(ansehen.messurteile(FAKTEN, "9:16", None)["aufloesung"]["urteil"], "ok")
        self.assertEqual(ansehen.messurteile(FAKTEN, "16:9", None)["aufloesung"]["urteil"], "mangel")
        klein = dict(FAKTEN, breite=720, hoehe=1280)
        self.assertEqual(ansehen.messurteile(klein, "9:16", None)["aufloesung"]["urteil"], "mangel")
        self.assertEqual(ansehen.messurteile(FAKTEN), {})


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg fehlt")
class Gesamt(unittest.TestCase):
    """Echtes kleines Video, Attrappe statt Gemini."""

    @classmethod
    def setUpClass(cls):
        cls.ordner = tempfile.mkdtemp()
        cls.video = os.path.join(cls.ordner, "probe.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=25", "-f", "lavfi",
                        "-i", "sine=f=440", "-t", "2", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-c:a", "aac",
                        "-shortest", cls.video], check=True)

    def lauf(self, attrappe, *extra):
        aus = os.path.join(self.ordner, "aus.json")
        puffer = io.StringIO()
        with redirect_stdout(puffer):
            code = ansehen.main([self.video, "--beschreibung", "Testbild", "--json", aus, *extra], oeffnen=attrappe)
        return code, json.load(open(aus, encoding="utf-8")), puffer.getvalue()

    def test_kein_zugang_exit3_mit_hinweis_auf_selbstpruefung(self):
        code, j, text = self.lauf(Attrappe(http_fehler(401)))
        self.assertEqual(code, 3)
        self.assertEqual(j["status"], "kein_zugang")
        self.assertIn("messen.py", text)
        self.assertEqual(j["gemessen"]["breite"], 1080)

    def test_messung_schlaegt_modell(self):
        code, j, text = self.lauf(Attrappe(json.dumps(GUT)), "--dauer", "15", "--format", "9:16")
        self.assertEqual(code, 1)
        self.assertEqual(j["pruefliste"]["laenge"]["urteil"], "mangel")
        self.assertEqual(j["pruefliste"]["aufloesung"]["urteil"], "ok")
        self.assertIn("Google", text)

    def test_alles_ok(self):
        code, j, _ = self.lauf(Attrappe(json.dumps(GUT)), "--dauer", "2")
        self.assertEqual(code, 0)
        self.assertFalse(j["verkleinert"])

    def test_grosse_datei_wird_verkleinert_original_bleibt(self):
        vorher = open(self.video, "rb").read()
        f = ansehen.fakten(self.video)
        with tempfile.TemporaryDirectory() as t:
            datei, klein = ansehen.vorschau(self.video, dict(f, bytes=ansehen.MAX_BYTES + 1), t)
            self.assertTrue(klein)
            self.assertEqual(ansehen.fakten(datei)["hoehe"], 1280)
        self.assertEqual(open(self.video, "rb").read(), vorher)

    def test_zu_gross_auch_verkleinert(self):
        with mock.patch.object(ansehen, "MAX_BYTES", 100):
            with self.assertRaises(SystemExit):
                self.lauf(Attrappe(json.dumps(GUT)))


if __name__ == "__main__":
    unittest.main()
