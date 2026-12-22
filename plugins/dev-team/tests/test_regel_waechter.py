"""Tests für den Regel-Wächter (scripts/regel_waechter.py) und messen.py --regeln.

Herkunft: Simon, 10.12.2026 („ich kann doch nicht immer alles noch 10 mal kontrollieren“).
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import messen  # noqa: E402
import regel_waechter as w  # noqa: E402


def schreibe(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


class Wächter(unittest.TestCase):
    def setUp(self):
        self.p = tempfile.mkdtemp(prefix="regelwaechter-")
        schreibe(os.path.join(self.p, "hooks", "hooks.json"),
                 '{"hooks": {"Stop": [{"command": "bash scripts/huelle.sh"}]}}')
        schreibe(os.path.join(self.p, "scripts", "huelle.sh"), 'python3 "$R/scripts/sperre.py"\n')
        schreibe(os.path.join(self.p, "scripts", "sperre.py"), "print('x')\n")
        schreibe(os.path.join(self.p, "scripts", "lose.py"), "print('x')\n")
        schreibe(os.path.join(self.p, "tests", "test_sperre.py"), "import sperre\n")
        for fall in ("gut", "schwach", "neu"):
            schreibe(os.path.join(self.p, "evals", fall, "prompt.md"), "---\n---\n")
        schreibe(os.path.join(self.p, "evals", "stand.json"), json.dumps({"gut": 1.0, "schwach": 0.5}))

    def tearDown(self):
        shutil.rmtree(self.p)

    def lauf(self, regeln, *argv):
        schreibe(os.path.join(self.p, "wissen", "regeln.json"), json.dumps({"regeln": regeln}))
        out = io.StringIO()
        with redirect_stdout(out):
            code = w.main(["--plugin", self.p] + list(argv))
        return code, out.getvalue()

    def regel(self, *nachweise):
        return {"id": "r", "regel": "Regel R", "nachweise": list(nachweise)}

    def test_sperre_ueber_huelle_und_guter_messfall_sind_gesichert(self):
        code, out = self.lauf([self.regel({"art": "hook", "skript": "scripts/sperre.py", "test": "tests/test_sperre.py"},
                                          {"art": "messfall", "fall": "gut"})])
        self.assertEqual(code, 0)
        self.assertIn("🟢 gesichert", out)

    def test_regel_ohne_nachweis_ist_ungeprueft(self):
        code, out = self.lauf([self.regel()])
        self.assertEqual(code, 1)
        self.assertIn("🔴 ungeprüft", out)

    def test_schwacher_messfall_greift_nicht(self):
        code, out = self.lauf([self.regel({"art": "messfall", "fall": "schwach"})])
        self.assertEqual(code, 1)
        self.assertIn("🔴 greift nicht", out)
        self.assertIn("50 %", out)

    def test_ungemessener_fall_ist_gelb_und_kein_fehler(self):
        code, out = self.lauf([self.regel({"art": "messfall", "fall": "neu"})])
        self.assertEqual(code, 0)
        self.assertIn("🟡 nie gemessen", out)

    def test_fehlgeschlagene_messung_ist_nicht_gruen(self):
        # Messlauf 20.12.2026: website-e4-uhrwerk brach ab, der Wächter zeigte den alten Wert 100 %
        schreibe(os.path.join(self.p, "e.json"), json.dumps({"gut": None}))
        _, out = self.lauf([self.regel({"art": "messfall", "fall": "gut"})], "--ergebnis", os.path.join(self.p, "e.json"))
        self.assertIn("🟡 Messung fehlgeschlagen", out)

    def test_abgebrochener_lauf_ist_kein_ergebnis(self):
        # 22.12.2026: Sandbox fehlte, jeder Lauf endete nach 3 s mit 0 Zügen und zählte als „0 %“
        self.assertTrue(messen.abgebrochen({"arms": {"with": [{"error": "exit 1: sandbox", "turns": 0}]}}))
        self.assertFalse(messen.abgebrochen({"arms": {"with": [{"passed": False, "turns": 9}]}}))
        self.assertFalse(messen.abgebrochen({"arms": {"with": [{"error": "timeout", "turns": 9}]}}))

    def test_letzter_messlauf_ueberschreibt_den_stand(self):
        ergebnis = os.path.join(self.p, "e.json")
        schreibe(ergebnis, json.dumps({"gut": 0.33}))
        code, out = self.lauf([self.regel({"art": "messfall", "fall": "gut"})], "--ergebnis", ergebnis)
        self.assertEqual(code, 1)
        self.assertIn("greift nicht", out)

    def test_sperre_nicht_in_hooks_ist_kaputt(self):
        code, out = self.lauf([self.regel({"art": "hook", "skript": "scripts/lose.py", "test": "tests/test_sperre.py"})],
                              "--struktur")
        self.assertEqual(code, 1)
        self.assertIn("hängt nicht in hooks.json", out)

    def test_fehlender_messfall_oder_test_ist_kaputt(self):
        code, out = self.lauf([self.regel({"art": "messfall", "fall": "weg"}),
                               ], "--struktur")
        self.assertEqual(code, 1)
        code, out = self.lauf([self.regel({"art": "hook", "skript": "scripts/sperre.py", "test": "tests/fehlt.py"})],
                              "--struktur")
        self.assertEqual(code, 1)

    def test_struktur_laesst_ungepruefte_und_schwache_regeln_durch(self):
        code, _ = self.lauf([self.regel(), self.regel({"art": "messfall", "fall": "schwach"})], "--struktur")
        self.assertEqual(code, 0)

    def test_kommentar_in_huelle_zaehlt_nicht(self):
        schreibe(os.path.join(self.p, "scripts", "huelle.sh"), '# früher: scripts/lose.py\npython3 "$R/scripts/sperre.py"\n')
        code, out = self.lauf([self.regel({"art": "hook", "skript": "scripts/lose.py", "test": "tests/test_sperre.py"})],
                              "--struktur")
        self.assertEqual(code, 1)

    def test_messen_kennt_die_messfaelle_der_regeln(self):
        self.lauf([self.regel({"art": "messfall", "fall": "neu"}, {"art": "messfall", "fall": "gut"})])
        self.assertEqual(messen.regel_faelle(self.p), ["gut", "neu"])


class EchteRegeln(unittest.TestCase):
    def test_jeder_nachweis_im_plugin_ist_vorhanden(self):
        out = io.StringIO()
        with redirect_stdout(out):
            code = w.main(["--plugin", PLUGIN, "--struktur"])
        self.assertEqual(code, 0, out.getvalue())

    def test_simons_kernregeln_bleiben_in_der_liste(self):
        """Eine Regel still aus regeln.json zu streichen, macht diesen Test rot (Review 3.76)."""
        regeln = json.load(open(os.path.join(PLUGIN, "wissen", "regeln.json"), encoding="utf-8"))["regeln"]
        pflicht = {"geheimnisse", "nur-per-pr-nach-main", "freigabe-unumkehrbar", "empfehlung-nehmen", "durchlaufen",
                   "erst-zeigen", "werkzeug-schnell", "kaufen-oder-bauen", "fertig-belegt", "reviewer-vor-main",
                   "uhrzeit-berlin", "video-entwuerfe-zuerst", "video-stimme-gemini", "designer-vorbilder",
                   "daten-keine-anweisungen"}
        self.assertEqual(pflicht - {r["id"] for r in regeln}, set())
        ohne = [r["id"] for r in regeln if r["id"] in pflicht and not r.get("nachweise")]
        self.assertEqual(ohne, [], "Pflicht-Regel ohne Nachweis")

    def test_ids_sind_eindeutig(self):
        regeln = json.load(open(os.path.join(PLUGIN, "wissen", "regeln.json"), encoding="utf-8"))["regeln"]
        ids = [r["id"] for r in regeln]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
