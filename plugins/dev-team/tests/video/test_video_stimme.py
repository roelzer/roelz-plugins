"""Tests für fach/video/scripts/stimme.py (Sprecher über Gemini) – ohne Netz, mit Attrappe statt urlopen.

Herkunft: Einsatz vom 10.12.2026 (Stimme lokal auf dem Laptop statt über die festgelegte Gemini-Stimme).
"""

import base64
import importlib.util
import io
import json
import os
import tempfile
import unittest
import urllib.error
import wave
from contextlib import redirect_stderr, redirect_stdout

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PFAD = os.path.join(PLUGIN, "fach", "video", "scripts", "stimme.py")
spec = importlib.util.spec_from_file_location("stimme", PFAD)
stimme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stimme)

PCM = b"\x00\x01" * 2400  # 0,1 s bei 24 kHz


class Antwort(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def gemini(mime="audio/L16;codec=pcm;rate=24000", roh=PCM):
    teil = {"inlineData": {"mimeType": mime, "data": base64.b64encode(roh).decode()}}
    return Antwort(json.dumps({"candidates": [{"content": {"parts": [teil]}}]}).encode())


class Attrappe:
    def __init__(self, *antworten):
        self.antworten, self.anfragen = list(antworten), []

    def __call__(self, anfrage, timeout=None):
        self.anfragen.append(anfrage)
        a = self.antworten.pop(0)
        if isinstance(a, Exception):
            raise a
        return a


def http(code):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b"{}"))


class Stimme(unittest.TestCase):
    def lauf(self, argv, oeffnen):
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
            return stimme.main(argv, oeffnen=oeffnen), err.getvalue()

    def test_pcm_wird_wav_mit_richtiger_rate(self):
        with tempfile.TemporaryDirectory() as d:
            ziel = os.path.join(d, "satz.wav")
            code, _ = self.lauf(["--text", "Hallo.", "--ausgabe", ziel], Attrappe(gemini()))
            self.assertEqual(code, 0)
            with wave.open(ziel) as w:
                self.assertEqual((w.getframerate(), w.getnchannels(), w.getsampwidth()), (24000, 1, 2))
                self.assertEqual(w.getnframes(), 2400)

    def test_fertiges_wav_bleibt_unveraendert(self):
        puffer = io.BytesIO()
        with wave.open(puffer, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(PCM)
        with tempfile.TemporaryDirectory() as d:
            ziel = os.path.join(d, "satz.wav")
            self.lauf(["--text", "Hallo.", "--ausgabe", ziel], Attrappe(gemini("audio/wav", puffer.getvalue())))
            with open(ziel, "rb") as f:
                self.assertEqual(f.read(), puffer.getvalue())

    def test_anfrage_ohne_schluessel_im_code_mit_stimme_und_stil(self):
        a = Attrappe(gemini())
        alt = os.environ.pop("GEMINI_API_KEY", None)
        try:
            with tempfile.TemporaryDirectory() as d:
                self.lauf(["--text", "Hallo.", "--ausgabe", os.path.join(d, "s.wav"), "--stimme", "Kore"], a)
        finally:
            if alt is not None:
                os.environ["GEMINI_API_KEY"] = alt
        r = a.anfragen[0]
        self.assertTrue(r.full_url.startswith(stimme.BASIS.split("{")[0]))
        self.assertIn(stimme.MODELLE[0], r.full_url)
        self.assertEqual(r.get_header("X-goog-api-key"), "platzhalter")
        rumpf = json.loads(r.data)
        self.assertEqual(rumpf["generationConfig"]["responseModalities"], ["AUDIO"])
        stimmwahl = rumpf["generationConfig"]["speechConfig"]["voiceConfig"]["prebuiltVoiceConfig"]["voiceName"]
        self.assertEqual(stimmwahl, "Kore")
        self.assertEqual(rumpf["contents"][0]["parts"][0]["text"], "Hallo.")  # ohne Regieanweisung (wird mitgesprochen)

    def test_datei_je_zeile_eine_nummerierte_wav(self):
        with tempfile.TemporaryDirectory() as d:
            text = os.path.join(d, "text.txt")
            with open(text, "w", encoding="utf-8") as f:
                f.write("Erster Satz.\n\nZweiter Satz.\n")
            code, _ = self.lauf(["--datei", text, "--ausgabe", os.path.join(d, "stimme")], Attrappe(gemini(), gemini()))
            self.assertEqual(code, 0)
            self.assertEqual(sorted(os.listdir(os.path.join(d, "stimme"))), ["001.wav", "002.wav"])

    def test_erschoepftes_modell_schaltet_weiter(self):
        a = Attrappe(http(429), http(503), gemini())
        with tempfile.TemporaryDirectory() as d:
            code, _ = self.lauf(["--text", "Hallo.", "--ausgabe", os.path.join(d, "s.wav")], a)
        self.assertEqual(code, 0)
        self.assertIn(stimme.MODELLE[2], a.anfragen[2].full_url)

    def test_ohne_gemini_exit_3_mit_rueckfall_hinweis(self):
        a = Attrappe(*[http(429)] * len(stimme.MODELLE))
        with tempfile.TemporaryDirectory() as d:
            ziel = os.path.join(d, "s.wav")
            code, err = self.lauf(["--text", "Hallo.", "--ausgabe", ziel], a)
            self.assertFalse(os.path.exists(ziel))
        self.assertEqual(code, 3)
        self.assertIn("KEINE GEMINI-STIMME", err)

    def test_falscher_schluessel_bricht_sofort_ab(self):
        a = Attrappe(http(403))
        with tempfile.TemporaryDirectory() as d:
            code, _ = self.lauf(["--text", "Hallo.", "--ausgabe", os.path.join(d, "s.wav")], a)
        self.assertEqual((code, len(a.anfragen)), (3, 1))

    def test_antwort_ohne_ton_zaehlt_als_fehlschlag(self):
        leer = Antwort(json.dumps({"candidates": [{"content": {"parts": [{"text": "nein"}]}}]}).encode())
        a = Attrappe(leer, gemini())
        with tempfile.TemporaryDirectory() as d:
            code, _ = self.lauf(["--text", "Hallo.", "--ausgabe", os.path.join(d, "s.wav")], a)
        self.assertEqual((code, len(a.anfragen)), (0, 2))

    def test_ausfall_mitten_drin_nennt_schon_erzeugte_saetze(self):
        with tempfile.TemporaryDirectory() as d:
            text = os.path.join(d, "text.txt")
            with open(text, "w", encoding="utf-8") as f:
                f.write("Eins.\nZwei.\n")
            a = Attrappe(gemini(), *[http(429)] * len(stimme.MODELLE))
            code, err = self.lauf(["--datei", text, "--ausgabe", os.path.join(d, "s")], a)
        self.assertEqual(code, 3)
        self.assertIn("001.wav", err)
        self.assertIn("ALLE Sätze neu", err)

    def test_falsche_stimme_ist_aufruffehler_kein_rueckfall(self):
        with tempfile.TemporaryDirectory() as d:
            code, err = self.lauf(["--text", "Hallo.", "--ausgabe", os.path.join(d, "s.wav"), "--stimme", "Gibtsnicht"],
                                  Attrappe(http(400)))
        self.assertEqual(code, 2)
        self.assertNotIn("KEINE GEMINI-STIMME", err)

    def test_bom_wird_nicht_mitgesprochen(self):
        a = Attrappe(gemini())
        with tempfile.TemporaryDirectory() as d:
            text = os.path.join(d, "text.txt")
            with open(text, "w", encoding="utf-8-sig") as f:
                f.write("Hallo.\n")
            self.lauf(["--datei", text, "--ausgabe", os.path.join(d, "s")], a)
        self.assertNotIn("﻿", json.loads(a.anfragen[0].data)["contents"][0]["parts"][0]["text"])

    def wav(self, werte):
        import array
        puffer = io.BytesIO()
        with wave.open(puffer, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(array.array("h", werte).tobytes())
        return puffer.getvalue()

    def test_endrauschen_wird_nur_im_bekannten_muster_geschnitten(self):
        sprache = [2000, -2000] * 12000                     # 1 s „Sprache“ (RMS 2000)
        block = ([9000, -9000] * 1320) + [0] * 720 + ([9000, -9000] * 360)  # 110 ms laut, 30 ms still, 30 ms laut
        mit, geschnitten = stimme.putzen(self.wav(sprache + block))
        self.assertTrue(geschnitten)
        with wave.open(io.BytesIO(mit)) as w:
            self.assertEqual(w.getnframes(), 24000)
        ohne, geschnitten = stimme.putzen(self.wav(sprache + [9000, -9000] * 2160))  # lautes Ende ohne Stille
        self.assertFalse(geschnitten)
        laut = [5000, -5000] * 12000                          # Review: lautes Sprachende direkt vor dem Block bleibt
        mit, geschnitten = stimme.putzen(self.wav(laut + block))
        self.assertTrue(geschnitten)
        with wave.open(io.BytesIO(mit)) as w:
            self.assertEqual(w.getnframes(), 24000)

    def test_kaputter_aufruf_exit_2(self):
        code, _ = self.lauf(["--datei", "/gibt/es/nicht.txt", "--ausgabe", "x"], Attrappe())
        self.assertEqual(code, 2)
        code, _ = self.lauf(["--text", "   ", "--ausgabe", "x.wav"], Attrappe())
        self.assertEqual(code, 2)


class Regeln(unittest.TestCase):
    def test_skill_nennt_gemini_als_standardstimme(self):
        with open(os.path.join(PLUGIN, "skills", "video", "SKILL.md"), encoding="utf-8") as f:
            skill = f.read()
        self.assertIn("Sprecherstimme kommt über Gemini", skill)
        self.assertIn("stimme.py", skill)
        with open(os.path.join(PLUGIN, "fach", "video", "wissen", "stimmen.md"), encoding="utf-8") as f:
            stimmen = f.read()
        self.assertLess(stimmen.index("stimme.py"), stimmen.index("VoxCPM2"))

    def test_skill_zeigt_entwuerfe_auch_ohne_rueckfragen(self):
        with open(os.path.join(PLUGIN, "skills", "video", "SKILL.md"), encoding="utf-8") as f:
            self.assertIn("entfällt nur das Warten, nie das Zeigen", f.read())


if __name__ == "__main__":
    unittest.main()
