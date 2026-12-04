"""Tests der Geheimnis-Suche. Alle Werte sind erfunden und werden zur Laufzeit zusammengesetzt."""
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geheimnisse  # noqa: E402

GH = "gh" + "p_" + "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1xY3zA5"
AWS = "AK" + "IA" + "QWERTZUIOPLKJHGF"
ANT = "sk-" + "ant-" + "api03-q8Wv2Lr7Tn4Kp1Zm9Xc6Bd3Hf0"
PEM = "-----BEGIN " + "RSA PRIVATE KEY-----"


def arten(text):
    return [a for _, a in geheimnisse.funde_in_text(text)]


class Erkennt(unittest.TestCase):
    def test_schluessel_bekannter_anbieter(self):
        self.assertEqual(arten("token = '%s'" % GH)[0], "GitHub-Token")
        self.assertIn("AWS-Zugangsschlüssel", arten("aws=%s" % AWS))
        self.assertIn("Anthropic-API-Schlüssel", arten(ANT))
        self.assertIn("privater Schlüssel", arten(PEM))

    def test_zugangsdaten_in_adresse_und_feste_passwoerter(self):
        self.assertIn("Zugangsdaten in einer Adresse", arten("DB=postgres://admin:" + "Qx7vLm2pRt9w@db.intern:5432/app"))
        self.assertIn("fest eingetragenes Geheimnis", arten('DB_PASSWORD = "' + 'Qx7vLm2pRt9wZk4' + '"'))
        self.assertIn("fest eingetragenes Geheimnis", arten('"apiKey": "' + 'a8f9c2e1b7d64f0a9c3e' + '"'))

    def test_zeilennummer_stimmt(self):
        self.assertEqual(geheimnisse.funde_in_text("a\nb\n" + PEM)[0][0], 3)


class LaesstInRuhe(unittest.TestCase):
    def test_beispielwerte_und_variablen(self):
        for zeile in ('password = "${DB_PASSWORD}"', 'api_key: "<dein-schluessel>"', "AKIAIOSFODNN7EXAMPLE",
                      'secret = os.environ["APP_SECRET"]', 'token = "xxxxxxxxxxxxxxxx"', "password = changeme_please",
                      'passwort = "kurz"', "https://user:${PASS}@host"):
            self.assertEqual(arten(zeile), [], zeile)

    def test_ausnahme_nur_mit_grund(self):
        self.assertEqual(arten(PEM + "  # geheimnis-pruefung: erlaubt – Testmuster"), [])
        self.assertEqual(arten(PEM + "  # geheimnis-pruefung: erlaubt"), ["privater Schlüssel"])


class GanzerLauf(unittest.TestCase):
    def test_exit_und_kein_wert_in_der_ausgabe(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name, inhalt in (("gut.txt", "nichts\n"), ("schlecht.env", "TOKEN=%s\n" % GH), ("bild.bin", "\0" + GH)):
                with open(os.path.join(tmp, name), "w") as f:
                    f.write(inhalt)
            skript = os.path.join(os.path.dirname(os.path.abspath(__file__)), "geheimnisse.py")
            r = subprocess.run([sys.executable, skript, "gut.txt", "bild.bin"], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            r = subprocess.run([sys.executable, skript, "gut.txt", "schlecht.env"], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("schlecht.env:1 – GitHub-Token", r.stdout)
            self.assertNotIn(GH, r.stdout)


if __name__ == "__main__":
    unittest.main()
