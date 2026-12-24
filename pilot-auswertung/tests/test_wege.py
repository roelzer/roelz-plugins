import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import wege  # noqa: E402


class TestWege(unittest.TestCase):
    def prompt(self, aufgabe, weg):
        return wege.fall_dateien(aufgabe, weg)["wg-%s/prompt.md" % aufgabe]

    def test_wege_unterscheiden_sich_nur_im_vorsatz(self):
        for aufgabe in ("p1", "a5", "a6", "s1", "s4"):
            ohne = self.prompt(aufgabe, "ohne")
            self.assertEqual(ohne, self.prompt(aufgabe, "fremd"))
            for weg in ("stand", "voll"):
                mit = self.prompt(aufgabe, weg)
                self.assertEqual(mit.count("/dev-team:auftrag"), 1)
                self.assertEqual(mit.replace(wege.WEGE[weg][1], "", 1), ohne)

    def test_ausgangsstand_wie_eingefroren(self):
        for aufgabe, m in (("a5", wege.vg), ("p2", wege.ps.vg), ("s3", wege.sw.vg)):
            self.assertEqual(wege.fall_dateien(aufgabe, "stand")["wg-%s/scaffold.sh" % aufgabe], m.scaffold_text(aufgabe))

    def test_auswertung(self):
        def lauf(schwer, kosten):
            return ({"auftrag": "p1", "arm": "x", "kosten_usd": kosten, "dauer_s": 60, "agent_aufrufe": 1},
                    {"bestanden": not schwer, "schwer": schwer, "robust": [3, 4]})
        z = wege.auswerten([lauf(0, 1.0), lauf(2, 3.0)])[("p1", "x")]
        self.assertEqual((z["n"], z["bestanden"], z["mit_schwer"], z["kosten"], z["robust"]), (2, 1, 1, 2.0, 0.75))


if __name__ == "__main__":
    unittest.main()
