"""Bild-KI-Hintergrund + Live-Overlay (17.12.2026): nur kostenlose Wege, Werte nie im Bild, Werte als Overlay."""
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from unittest import mock

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import bild_ki  # noqa: E402


class Umgebung(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.d)
        zaehler = mock.patch.object(bild_ki, "ZAEHLER", os.path.join(self.d, "zaehler.json"))
        zaehler.start()
        self.addCleanup(zaehler.stop)
        self.ziel = os.path.join(self.d, "design", "bild-ki", "heizhaus.jpg")

    def umgebung(self, **werte):
        p = mock.patch.dict(os.environ, werte, clear=False)
        p.start()
        self.addCleanup(p.stop)
        for k in ("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN"):
            if k not in werte:
                os.environ.pop(k, None)


class Motiv(Umgebung):
    def test_zahlen_und_einheiten_im_motiv_abgelehnt(self):
        for motiv in ("Kessel mit 80 °C", "Puffer 3 Schichten", "Leistung in kW", "Anzeige 64%"):
            with self.assertRaises(ValueError, msg=motiv):
                bild_ki.prompt_bauen(motiv)

    def test_prompt_verbietet_text_und_ziffern(self):
        p = bild_ki.prompt_bauen("Heizhaus mit zwei Hackschnitzelkesseln, Puffer und Rohren")
        self.assertIn("no numbers", p)
        self.assertIn("no text", p)
        self.assertIn("no screens or displays showing values", p)

    def test_erzeugen_mit_zahl_schreibt_nichts(self):
        self.umgebung()
        rc = bild_ki.main(["erzeugen", "--motiv", "Kessel bei 90 Grad", "--ziel", self.ziel])
        self.assertEqual(rc, 2)
        self.assertFalse(os.path.exists(os.path.dirname(self.ziel)))


class HandWeg(Umgebung):
    def test_ohne_zugang_auftrag_und_herkunft(self):
        self.umgebung()
        with mock.patch("urllib.request.urlopen") as netz:
            rc = bild_ki.main(["erzeugen", "--motiv", "Heizhaus mit zwei Kesseln", "--ziel", self.ziel])
        netz.assert_not_called()
        self.assertEqual(rc, 3)
        auftrag = open(self.ziel[:-4] + ".auftrag.md", encoding="utf-8").read()
        self.assertIn("Gemini-App", auftrag)
        self.assertIn("no numbers", auftrag)
        herkunft = json.load(open(self.ziel[:-4] + ".herkunft.json", encoding="utf-8"))
        self.assertEqual(herkunft["ergebnis"], "offen")
        self.assertIn("Overlay", herkunft["hinweis"])


class Cloudflare(Umgebung):
    BILD = b"\xff\xd8" + b"J" * 300

    def antwort(self):
        r = mock.MagicMock()
        r.__enter__.return_value = io.BytesIO(json.dumps({"result": {"image": base64.b64encode(self.BILD).decode()}}).encode())
        return r

    def test_kostenloses_modell_bild_gespeichert_und_gezaehlt(self):
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="testwert")
        with mock.patch("urllib.request.urlopen", return_value=self.antwort()) as netz, \
                mock.patch.object(bild_ki, "pruefen_bild", return_value=0):
            rc = bild_ki.main(["erzeugen", "--motiv", "Heizhaus mit zwei Kesseln", "--ziel", self.ziel])
        self.assertEqual(rc, 0)
        anfrage = netz.call_args[0][0]
        self.assertIn("/ai/run/@cf/black-forest-labs/flux-1-schnell", anfrage.full_url)
        self.assertEqual(open(self.ziel, "rb").read(), self.BILD)
        self.assertEqual(bild_ki.zaehler_lesen()["anzahl"], 1)

    def test_tagesgrenze_sperrt_ohne_netz(self):
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="testwert")
        os.makedirs(os.path.dirname(bild_ki.ZAEHLER), exist_ok=True)
        json.dump({"tag": bild_ki.heute(), "anzahl": bild_ki.TAGESGRENZE}, open(bild_ki.ZAEHLER, "w"))
        with mock.patch("urllib.request.urlopen") as netz:
            rc = bild_ki.main(["erzeugen", "--motiv", "Heizhaus", "--ziel", self.ziel])
        self.assertEqual(rc, 4)
        netz.assert_not_called()

    def test_netzfehler_faellt_auf_hand_weg(self):
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="testwert")
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("weg")):
            rc = bild_ki.main(["erzeugen", "--motiv", "Heizhaus", "--ziel", self.ziel])
        self.assertEqual(rc, 3)
        self.assertTrue(os.path.exists(self.ziel[:-4] + ".auftrag.md"))

    def test_zeitueberschreitung_faellt_auf_hand_weg(self):
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="testwert")
        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError("zu langsam")):
            self.assertEqual(bild_ki.main(["erzeugen", "--motiv", "Heizhaus", "--ziel", self.ziel]), 3)

    def test_leere_bilddaten_nicht_gespeichert_nicht_gezaehlt(self):
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="testwert")
        r = mock.MagicMock()
        r.__enter__.return_value = io.BytesIO(json.dumps({"result": {"image": ""}}).encode())
        with mock.patch("urllib.request.urlopen", return_value=r):
            self.assertEqual(bild_ki.main(["erzeugen", "--motiv", "Heizhaus", "--ziel", self.ziel]), 3)
        self.assertFalse(os.path.exists(self.ziel))
        self.assertEqual(bild_ki.zaehler_lesen()["anzahl"], 0)

    def test_neuer_lauf_setzt_altes_ok_zurueck(self):
        os.makedirs(os.path.dirname(self.ziel))
        json.dump({"ergebnis": "ok", "ziffern_geprueft": True, "quelle": "alt", "funde": ["12"]},
                  open(self.ziel[:-4] + ".herkunft.json", "w"))
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="testwert")
        with mock.patch("urllib.request.urlopen", side_effect=urllib.error.URLError("weg")):
            bild_ki.main(["erzeugen", "--motiv", "Heizhaus", "--ziel", self.ziel])
        h = json.load(open(self.ziel[:-4] + ".herkunft.json"))
        self.assertEqual((h["ergebnis"], h["ziffern_geprueft"]), ("offen", False))
        self.assertNotIn("funde", h)
        self.assertIn("hand-weg", h["quelle"])

    def test_schluessel_nie_ausgegeben(self):
        self.umgebung(CLOUDFLARE_ACCOUNT_ID="konto", CLOUDFLARE_API_TOKEN="geheim-testwert")
        with mock.patch("urllib.request.urlopen", side_effect=RuntimeError("kaputt geheim-testwert")), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as aus:
            bild_ki.main(["erzeugen", "--motiv", "Heizhaus", "--ziel", self.ziel])
        self.assertNotIn("geheim-testwert", aus.getvalue())


def bild_mit_text(pfad, text):
    from PIL import Image, ImageDraw, ImageFont
    b = Image.new("RGB", (900, 400), (30, 30, 30))
    try:
        schrift = ImageFont.truetype("DejaVuSans-Bold.ttf", 120)
    except OSError:
        schrift = ImageFont.load_default(size=120)
    if text:
        ImageDraw.Draw(b).text((60, 120), text, fill=(240, 240, 240), font=schrift)
    else:
        ImageDraw.Draw(b).ellipse((300, 100, 600, 300), fill=(120, 60, 30))
    b.save(pfad)


def pil_da():
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


@unittest.skipUnless(shutil.which("tesseract") and pil_da(), "tesseract/PIL fehlt")
class Pruefen(Umgebung):
    def test_ziffern_im_bild_abgelehnt(self):
        pfad = os.path.join(self.d, "mit.png")
        bild_mit_text(pfad, "78,4 °C")
        self.assertEqual(bild_ki.main(["pruefen", pfad]), 2)
        self.assertEqual(json.load(open(pfad[:-4] + ".herkunft.json"))["ergebnis"], "abgelehnt")

    def test_bild_ohne_text_ok(self):
        pfad = os.path.join(self.d, "ohne.png")
        bild_mit_text(pfad, "")
        self.assertEqual(bild_ki.main(["pruefen", pfad]), 0)
        self.assertTrue(json.load(open(pfad[:-4] + ".herkunft.json"))["ziffern_geprueft"])


class OhneTesseract(Umgebung):
    def test_kaputtes_bild_nicht_geprueft_statt_absturz(self):
        pfad = os.path.join(self.d, "kaputt.jpg")
        open(pfad, "wb").write(b"x")
        fehler = subprocess.CalledProcessError(1, "tesseract")
        with mock.patch("shutil.which", return_value="/usr/bin/tesseract"), \
                mock.patch.object(bild_ki, "ocr_funde", side_effect=fehler):
            self.assertEqual(bild_ki.main(["pruefen", pfad]), 5)

    def test_ehrlich_nicht_geprueft(self):
        pfad = os.path.join(self.d, "b.jpg")
        open(pfad, "wb").write(b"x")
        with mock.patch("shutil.which", return_value=None):
            self.assertEqual(bild_ki.main(["pruefen", pfad]), 5)
        self.assertEqual(json.load(open(pfad[:-4] + ".herkunft.json"))["ergebnis"], "nicht geprüft")


class Overlay(Umgebung):
    def test_werte_kommen_aus_der_quelle_nie_aus_dem_bild(self):
        bild = os.path.join(self.d, "design", "bild-ki", "h.jpg")
        os.makedirs(os.path.dirname(bild))
        open(bild, "wb").write(b"x")
        anker = os.path.join(self.d, "anker.json")
        json.dump({"titel": "Leitwarte", "datenquelle": "../../daten/status.json", "werte": [
            {"titel": "Kessel 1", "x": 30, "y": 40, "einheit": "°C", "quelle": "kessel1.kesseltemperatur_c"},
            {"titel": "Abgas <2>", "x": 60.5, "y": 20, "einheit": "°C", "quelle": "kessel2.abgastemperatur_c"}]},
            open(anker, "w"))
        ziel = os.path.join(self.d, "design", "referenz", "index.html")
        self.assertEqual(bild_ki.main(["overlay", "--bild", bild, "--anker", anker, "--ziel", ziel]), 0)
        s = open(ziel, encoding="utf-8").read()
        self.assertIn('src="../bild-ki/h.jpg"', s)
        self.assertEqual(s.count('<span class="zahl">n. v.</span>'), 2)
        self.assertIn('data-quelle="kessel1.kesseltemperatur_c"', s)
        self.assertIn("left:60.5%", s)
        self.assertIn("Abgas &lt;2&gt;", s)
        self.assertIn('"../../daten/status.json"', s)
        self.assertIn("KI-generiert", s)
        self.assertNotIn("78,4", s)


@unittest.skipUnless(shutil.which("node"), "node fehlt")
class OverlayImBrowser(Umgebung):
    """Die erzeugte Seite füllt die Werte aus der Quelle und zeigt „n. v.“ für fehlende (Playwright, falls da)."""

    def test_werte_und_nv(self):
        if subprocess.run(["node", "-e", "require('playwright')"], capture_output=True, cwd=PLUGIN).returncode:
            self.skipTest("Playwright fehlt")
        os.makedirs(os.path.join(self.d, "daten"))
        json.dump({"kessel1": {"kesseltemperatur_c": 78.4}, "kessel2": {"abgastemperatur_c": None}},
                  open(os.path.join(self.d, "daten", "status.json"), "w"))
        bild = os.path.join(self.d, "design", "bild-ki", "h.png")
        os.makedirs(os.path.dirname(bild))
        open(bild, "wb").write(bytes.fromhex(
            "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
            "1f15c4890000000d49444154789c6360f8cfc00000030101005c2b8f3d0000000049454e44ae426082"))
        anker = os.path.join(self.d, "anker.json")
        json.dump({"datenquelle": "/daten/status.json", "werte": [
            {"titel": "K1", "x": 30, "y": 40, "einheit": "°C", "quelle": "kessel1.kesseltemperatur_c"},
            {"titel": "Abgas K2", "x": 60, "y": 20, "einheit": "°C", "quelle": "kessel2.abgastemperatur_c"}]},
            open(anker, "w"))
        bild_ki.main(["overlay", "--bild", bild, "--anker", anker,
                      "--ziel", os.path.join(self.d, "design", "referenz", "index.html")])
        server = subprocess.Popen([sys.executable, "-u", "-m", "http.server", "0", "--bind", "127.0.0.1"], cwd=self.d,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.addCleanup(server.kill)
        zeile = server.stdout.readline()
        port = int(zeile.split("port ")[1].split()[0])
        js = f"""
const {{chromium}} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('http://127.0.0.1:{port}/design/referenz/index.html');
  await p.waitForFunction(() => document.querySelector('.zahl').textContent !== 'n. v.');
  const vorher = await p.$$eval('.zahl', e => e.map(x => x.textContent));
  await p.goto('http://127.0.0.1:{port}/design/referenz/index.html?quelle=https://fremd.example/x.json');
  await p.waitForFunction(() => document.querySelector('.zahl').textContent !== 'n. v.');
  console.log(JSON.stringify(await p.$$eval('.zahl', e => e.map(x => x.textContent))));
  await b.close();
}})();"""
        aus = subprocess.run(["node", "-e", js], capture_output=True, text=True, cwd=PLUGIN, timeout=60)
        self.assertEqual(json.loads(aus.stdout.strip().splitlines()[-1]), ["78,4 °C", "n. v."], aus.stderr)


class Verweise(unittest.TestCase):
    def test_designer_und_wissen_verweisen_auf_den_weg(self):
        designer = open(os.path.join(PLUGIN, "agents", "designer.md"), encoding="utf-8").read()
        self.assertIn("scripts/bild_ki.py", designer)
        self.assertIn("wissen/bild-ki.md", designer)
        wissen = open(os.path.join(PLUGIN, "wissen", "bild-ki.md"), encoding="utf-8").read()
        for muss in ("kostenlos", "Overlay", "n. v.", "Logo"):
            self.assertIn(muss, wissen)


if __name__ == "__main__":
    unittest.main()
