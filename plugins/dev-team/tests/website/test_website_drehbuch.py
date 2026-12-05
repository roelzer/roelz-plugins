"""W20: Das Drehbuch dosiert die Bewegung nach Zweck (Skill 2d, Simon 30.11.2026).
Erlebnisseite: das Wow zieht sich durch (handwerk.md 1c, Simon 24.11.2026). Normale Website: höchstens 2 laute Momente."""
import json
import os
import subprocess
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "website"))
ERLEBNIS = "Zweck: erlebnis\n\n"
WEBSITE = "Zweck: website\n\n"
KOPF = "| Abschnitt | laut/leise | Baustein | Übergang | Motiv | Farbe | Text |\n|---|---|---|---|---|---|---|\n"


def befunde(text):
    code = ("import { drehbuchBefunde } from %s; process.stdout.write(JSON.stringify(drehbuchBefunde(%s)))"
            % (json.dumps(os.path.join(PLUGIN, "scripts", "drehbuch.mjs")), json.dumps(text)))
    r = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, timeout=30)
    return json.loads(r.stdout)


class Drehbuch(unittest.TestCase):
    def test_durchgezogen_ohne_befund(self):
        zeilen = ["| Einstieg | laut | E1 | – | Fliese kippt | grau | – |",
                  "| Leistungen | laut | L1 | Karte schiebt sich | Fliese als Karte | terrakotta | – |",
                  "| Satz | leise | T1 | Farbwechsel | – | weiß | Wort für Wort |",
                  "| Ablauf | laut | A1 | deckt auf | Fliese Schicht | weiß | – |",
                  "| Referenzen | leise | R2 | zieht auf | – | anthrazit | – |",
                  "| Schluss | laut | S2 | Fußzeile aufgedeckt | letzte Fliese | anthrazit | Kernsatz |"]
        self.assertEqual(befunde(ERLEBNIS + KOPF + "\n".join(zeilen)), [])

    def test_nur_oben_laut_ist_p0(self):
        zeilen = ["| Einstieg | laut | E1 | – | Fliese | grau | – |"] + \
                 ["| %s | leise | – | einblenden | – | grau | – |" % n for n in ("Leistungen", "Ablauf", "Referenzen", "Team", "Kontakt")]
        b = befunde(ERLEBNIS + KOPF + "\n".join(zeilen))
        self.assertEqual([x[0] for x in b if x[1] == "W20"].count("P0"), 1)
        self.assertIn("mittleren und im unteren", b[0][2])

    def test_ruhige_website_ohne_befund(self):
        # Praxis-Training 30.11.2026: ein starker Moment oben, der Rest normal scrollend – darf nicht blockieren
        zeilen = ["| Einstieg | laut | E2 | – | Praxisfoto zieht auf | weiß | – |"] + \
                 ["| %s | normal scrollend | – | – | – | weiß | – |" % n for n in ("Sprechzeiten", "Leistungen", "Team", "Anfahrt", "Kontakt")]
        self.assertEqual(befunde(WEBSITE + KOPF + "\n".join(zeilen)), [])

    def test_website_mit_drei_lauten_ist_p0(self):
        zeilen = ["| %s | laut | E1 | Karte | Motiv | grau | – |" % n for n in ("Einstieg", "Leistungen", "Schluss")] + \
                 ["| Team | leise | – | – | – | grau | – |"]
        b = befunde(WEBSITE + KOPF + "\n".join(zeilen))
        self.assertEqual([x[0] for x in b], ["P0"])
        self.assertIn("3 laute Momente", b[0][2])

    def test_ohne_zweck_wie_website_mit_hinweis(self):
        zeilen = ["| Einstieg | laut | E1 | – | Motiv | grau | – |"] + \
                 ["| %s | leise | – | einblenden | – | grau | – |" % n for n in ("Leistungen", "Ablauf", "Kontakt")]
        b = befunde(KOPF + "\n".join(zeilen))
        self.assertEqual([x[0] for x in b], ["Hinweis"])
        self.assertIn("Zweck", b[0][2])

    def test_zweck_fett_geschrieben_wird_erkannt(self):
        zeilen = ["| Einstieg | laut | E1 | – | Motiv | grau | – |"] + \
                 ["| %s | leise | – | einblenden | – | grau | – |" % n for n in ("Leistungen", "Ablauf", "Kontakt", "Team", "Fuß")]
        b = befunde("**Zweck:** erlebnis\n\n" + KOPF + "\n".join(zeilen))
        self.assertIn("P0", [x[0] for x in b])

    def test_fehlendes_drehbuch_nur_hinweis(self):
        self.assertEqual([x[0] for x in befunde(None)], ["Hinweis"])


if __name__ == "__main__":
    unittest.main()
