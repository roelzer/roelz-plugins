"""Nach einer Fach-Sperre muss die letzte Nachricht wieder der ganze Bericht sein (Logo-Vergleich vom 22.12.2026)."""
import json
import os
import subprocess
import tempfile
import unittest

STOPP = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "fach", "stopp.mjs"))


def stopp(ordner):
    r = subprocess.run(["node", STOPP], input=json.dumps({"cwd": ordner}), cwd=ordner, capture_output=True, text=True,
                       env={**os.environ, "CLAUDE_PROJECT_DIR": ordner})
    return json.loads(r.stdout)["reason"] if r.stdout.strip() else ""


class FachStopp(unittest.TestCase):
    def test_sperre_verlangt_den_ganzen_bericht_neu(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "spiele", "probe"))
            with open(os.path.join(d, "spiele", "probe", "index.html"), "w") as f:
                f.write("<!doctype html><canvas></canvas>")
            grund = stopp(d)
        self.assertIn("Abschlussbericht noch einmal neu", grund)

    def test_ohne_fach_ordner_keine_sperre(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(stopp(d), "")


if __name__ == "__main__":
    unittest.main()
