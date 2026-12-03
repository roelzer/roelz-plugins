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


if __name__ == "__main__":
    unittest.main()
