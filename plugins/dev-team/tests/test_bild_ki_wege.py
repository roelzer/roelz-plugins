"""Bild-KI auch für Website und Video, Hand-Weg über den eingebauten Browser (Simon, 17.12.2026)."""
import os
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def lies(*teile):
    return open(os.path.join(PLUGIN, *teile), encoding="utf-8").read()


class BildKiWege(unittest.TestCase):
    def test_website_und_video_zeigen_auf_bild_ki(self):
        for teile in (("fach", "website", "wissen", "bilder.md"), ("skills", "video", "SKILL.md"),
                      ("skills", "website", "SKILL.md")):
            self.assertIn("wissen/bild-ki.md", lies(*teile), teile)

    def test_regeln_aus_der_messung(self):
        w = lies("wissen", "bild-ki.md")
        for pflicht in ("eingebauten Browser", "nie Ausschnitte hochziehen", "Kennzahlen ab 28 px", "teilweise KI-erzeugt"):
            self.assertIn(pflicht, w)

    def test_ci_bleibt_ohne_bild_ki(self):
        self.assertNotIn("bild-ki", lies("skills", "ci", "SKILL.md"))


if __name__ == "__main__":
    unittest.main()
