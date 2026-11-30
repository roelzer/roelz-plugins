"""Tests für scripts/blindtest.py (Kritik Runde 3: C las sich bei 32 px als Haus, das Prüfskript meldete nichts)."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "scripts", "blindtest.py")
BSP = os.path.join(PLUGIN, "tests", "beispiele")


def lauf(*args):
    return subprocess.run(["python3", SKRIPT, *args], capture_output=True, text=True)


class Blindtest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.routen = os.path.join(self.d, "routen")
        for r, svg in (("a", "gut/g1-schwalbe-zeichen.svg"), ("b", "gut/g2-ring-zeichen.svg"), ("c", "schlecht/s8-dreieck-quadrat-zeichen.svg")):
            os.makedirs(os.path.join(self.routen, r, "logo"))
            shutil.copy(os.path.join(BSP, svg), os.path.join(self.routen, r, "logo", "logo-zeichen.svg"))
            shutil.copy(os.path.join(BSP, "gut", "g4-holm-wort-quer.svg"), os.path.join(self.routen, r, "logo", "logo-quer.svg"))
        self.bt = os.path.join(self.d, "blindtest")

    def test_vorbereiten_neutral(self):
        r = lauf("vorbereiten", self.routen, self.bt, "--seed", "3")
        self.assertEqual(r.returncode, 0, r.stderr)
        bilder = sorted(os.listdir(os.path.join(self.bt, "bilder")))
        self.assertEqual(bilder, ["zeichen-%d-%d.png" % (i, px) for i in (1, 2, 3) for px in (32, 64)])
        from PIL import Image
        self.assertEqual(Image.open(os.path.join(self.bt, "bilder", "zeichen-1-32.png")).size, (32, 32))
        z = json.load(open(os.path.join(self.bt, "zuordnung.json")))
        self.assertEqual(sorted(x["route"] for x in z), ["a", "b", "c"])
        self.assertIn("nicht an den Agenten", open(os.path.join(self.bt, "zuordnung.md")).read())
        self.assertEqual(len(os.listdir(os.path.join(self.bt, "bilder"))), 6)   # Wortzeichen nur mit --auch-quer

    def test_auswerten_treffer_ist_p0(self):
        lauf("vorbereiten", self.routen, self.bt, "--seed", "3")
        z = {x["route"]: x["zeichen"] for x in json.load(open(os.path.join(self.bt, "zuordnung.json")))}
        antw = os.path.join(self.bt, "antworten-1.md")
        open(antw, "w").write(
            "## %s\nWas ist das: ein kleines Haus mit Giebel in einem Rahmen\nErinnert an: 1. Warndreieck 2. Glocke 3. Zelt\n"
            "Bei 64 px anders: nein\nSicher: hoch\n\n"
            "## %s\nWas ist das: ein Ring, kein Haus\nErinnert an: 1. Buchstabe O 2. Dichtung 3. Stempel\nSicher: mittel\n\n"
            "## %s\nWas ist das: eine Holzverbindung\nErinnert an: 1. Schwalbenschwanz 2. Puzzle 3. Krawatte\nSicher: mittel\n\n"
            "Kontext erhalten: nein\n" % (z["c"], z["b"], z["a"]))
        r = lauf("auswerten", antw)
        self.assertEqual(r.returncode, 1, r.stdout)
        e = json.load(open(os.path.join(self.bt, "ergebnis.json")))
        routen = {(t["route"], t["regel"]) for t in e["treffer"]}
        self.assertIn(("c", "Haus mit Dach"), routen)
        self.assertIn(("c", "Warndreieck"), routen)
        self.assertNotIn("b", {t["route"] for t in e["treffer"]})        # „kein Haus“ zählt nicht
        self.assertIn(("a", "Sperrliste"), routen)                      # Puzzleteil steht auf der Sperrliste
        self.assertTrue(any("Haus mit Dach" in t["zitat"] and "|" in t["zitat"] for t in e["treffer"]))   # wörtliche Regelzeile

    def test_ohne_treffer_und_ausstehend(self):
        lauf("vorbereiten", self.routen, self.bt)
        antw = os.path.join(self.bt, "antworten-1.md")
        open(antw, "w").write("## zeichen-1\nWas ist das: eine steile Linie mit Querstrich\nErinnert an: 1. Lineal 2. Maßband 3. Buchstabe h\n")
        self.assertEqual(lauf("auswerten", antw).returncode, 0)
        open(antw, "w").write("Blindtest ausstehend – Unteragent ohne Agent-Werkzeug\n")
        r = lauf("auswerten", antw)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ausstehend", r.stdout)


if __name__ == "__main__":
    unittest.main()


def test_einzeilen_format_und_leer_ist_kein_bestehen(tmp_path):
    import importlib.util, os
    spec = importlib.util.spec_from_file_location("bt", os.path.join(os.path.dirname(__file__), "..", "scripts", "blindtest.py"))
    bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
    kl = os.path.join(os.path.dirname(__file__), "..", "wissen", "klischees.md")
    a = tmp_path / "a.md"
    a.write_text("zeichen-1: Was ist das? Ein Pfeil auf Schienen | Erinnert an: Pfeil nach rechts, Play-Symbol\n", encoding="utf-8")
    e = bt.auswerten(str(a), kl)
    assert e["zeichen"] == ["zeichen-1"] and not e["ok"] and e["treffer"]
    b = tmp_path / "b.md"
    b.write_text("Irgendwas ohne Zeichen-Kennung\n", encoding="utf-8")
    e = bt.auswerten(str(b), kl)
    assert not e["ok"] and e.get("fehler")
