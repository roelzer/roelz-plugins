import json
import os
import sys
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import messen  # noqa: E402


class TestMessen(unittest.TestCase):
    def test_kernfaelle_haben_stand(self):
        stand = json.load(open(os.path.join(PLUGIN, "evals", "stand.json"), encoding="utf-8"))
        kern = messen.faelle(os.path.join(PLUGIN, "evals"), alle=False)
        self.assertGreaterEqual(len(kern), 5)
        self.assertEqual(sorted(kern), sorted(stand))

    def test_rueckschritt_erst_nach_zwei_fehlschlaegen(self):
        _, r = messen.bewerten({"a": 1.0}, {"a": [0.0]})
        self.assertFalse(r)
        zeilen, r = messen.bewerten({"a": 1.0}, {"a": [0.0, 0.0]})
        self.assertTrue(r)
        self.assertIn("RÜCKSCHRITT", zeilen[0])

    def test_zweiter_lauf_besteht_kein_rueckschritt(self):
        _, r = messen.bewerten({"a": 1.0}, {"a": [0.0, 1.0]})
        self.assertFalse(r)

    def test_schwacher_stand_kein_rueckschritt(self):
        zeilen, r = messen.bewerten({"a": 0.5}, {"a": [0.0, 0.0]})
        self.assertFalse(r)
        self.assertIn("schwächer", zeilen[0])

    def test_neuer_fall_ohne_stand(self):
        zeilen, r = messen.bewerten({}, {"neu": [1.0]})
        self.assertFalse(r)
        self.assertIn("neu", zeilen[0])


import naechste_schritte  # noqa: E402


class TestNaechsteSchritte(unittest.TestCase):
    FERTIG = ("Das Skript `gesamtlaenge.py` liegt im Projektordner. Mit `beispiel.csv` gibt es 49,75 m aus. "
              "Der Test läuft grün. Aufruf: python gesamtlaenge.py beispiel.csv. Es liest Semikolon und Komma, "
              "die Summe läuft über Decimal, leere Werte werden übersprungen.")

    def test_fertig_ohne_vorschlag_blockiert(self):
        self.assertTrue(naechste_schritte.braucht_vorschlaege(self.FERTIG))

    def test_mit_naechsten_schritten_frei(self):
        self.assertFalse(naechste_schritte.braucht_vorschlaege(self.FERTIG + "\n\nNächste Schritte: 1. Excel-Import …"))

    def test_rueckfrage_frei(self):
        self.assertFalse(naechste_schritte.braucht_vorschlaege(self.FERTIG + " Welche Variante nehmen wir?"))

    def test_kurze_antwort_frei(self):
        self.assertFalse(naechste_schritte.braucht_vorschlaege("Erledigt."))

    def test_zwischenstand_ohne_fertig_frei(self):
        self.assertFalse(naechste_schritte.braucht_vorschlaege("Ich lese gerade die Dateien und plane die Pakete. " * 6))

    def test_hook_gibt_block_json(self):
        import subprocess
        aus = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "naechste_schritte.py")],
                             input=json.dumps({"last_assistant_message": self.FERTIG}).encode(), capture_output=True)
        self.assertEqual(json.loads(aus.stdout)["decision"], "block")
        # Schlussnachricht muss allein verständlich sein (entwurf-zuerst: Bewertung sieht nur die letzte Nachricht)
        grund = json.loads(aus.stdout)["reason"]
        self.assertIn("was entstanden ist und wo", grund)
        self.assertIn("jede Entscheidung mit Begründung", grund.replace("jede \n", "jede "))
        aus = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "naechste_schritte.py")],
                             input=json.dumps({"last_assistant_message": self.FERTIG, "stop_hook_active": True}).encode(),
                             capture_output=True)
        self.assertEqual(aus.stdout.strip(), b"")


if __name__ == "__main__":
    unittest.main()
