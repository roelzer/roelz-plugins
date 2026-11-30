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
            rj = {"firma": "Holm GmbH", "wortzeichen": "Holm"}
            if r == "a":
                rj["soll"] = ["Schwalbe", "Verbindung"]
            json.dump(rj, open(os.path.join(self.routen, r, "route.json"), "w"))
        self.bt = os.path.join(self.d, "blindtest")

    def test_vorbereiten_neutral(self):
        r = lauf("vorbereiten", self.routen, self.bt, "--seed", "3")
        self.assertEqual(r.returncode, 0, r.stderr)
        bilder = sorted(os.listdir(os.path.join(self.bt, "bilder")))
        self.assertEqual(bilder, sorted(["zeichen-%d-%d.png" % (i, px) for i in (1, 2, 3) for px in (32, 64)] +
                                        ["wort-%d-%d.png" % (i, px) for i in (1, 2, 3) for px in (24, 48)]))
        from PIL import Image
        self.assertEqual(Image.open(os.path.join(self.bt, "bilder", "zeichen-1-32.png")).size, (32, 32))
        self.assertEqual(Image.open(os.path.join(self.bt, "bilder", "wort-1-24.png")).height, 24 + 2 * 12)   # Höhe 24 + Rand
        z = json.load(open(os.path.join(self.bt, "zuordnung.json")))
        self.assertEqual(sorted(x["route"] for x in z if x["art"] == "zeichen"), ["a", "b", "c"])
        self.assertEqual({x["name"] for x in z if x["art"] == "wort"}, {"Holm"})
        self.assertEqual([x["soll"] for x in z if x["route"] == "a" and x["art"] == "zeichen"], [["Schwalbe", "Verbindung"]])
        self.assertIn("nicht an den Agenten", open(os.path.join(self.bt, "zuordnung.md")).read())
        lauf("vorbereiten", self.routen, self.bt, "--ohne-wort")
        self.assertEqual(len(os.listdir(os.path.join(self.bt, "bilder"))), 6)

    def test_auswerten_treffer_ist_p0(self):
        lauf("vorbereiten", self.routen, self.bt, "--seed", "3")
        z = {x["route"]: x["zeichen"] for x in json.load(open(os.path.join(self.bt, "zuordnung.json"))) if x["art"] == "zeichen"}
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
        self.assertTrue(any("Haus mit Dach" in t["zitat"] and t["zitat"][:1] in "-|" for t in e["treffer"]))   # wörtliche Regelzeile
        self.assertIn(("c", "Glocke", "P1"), {(t["route"], t["regel"], t["schwere"]) for t in e["treffer"]})   # schwächere Falle
        self.assertIn("keine Antwort zu wort-", e.get("fehler", ""))                                       # Wortmarken fehlen

    def antworten(self, zeichen_text, wort_text):
        z = json.load(open(os.path.join(self.bt, "zuordnung.json")))
        teile = []
        for x in z:
            if x["art"] == "zeichen":
                teile.append("## %s\n%s\n" % (x["zeichen"], zeichen_text(x["route"])))
            else:
                teile.append("## %s\nWas steht da: %s\nSicher: hoch\n" % (x["zeichen"], wort_text(x["route"])))
        antw = os.path.join(self.bt, "antworten-1.md")
        open(antw, "w").write("\n".join(teile) + "\nKontext erhalten: nein\n")
        return antw

    def test_ohne_treffer_und_ausstehend(self):
        lauf("vorbereiten", self.routen, self.bt)
        antw = self.antworten(lambda r: "Was ist das: eine Holzverbindung, Schwalbe\nErinnert an: 1. Lineal 2. Maßband 3. Buchstabe h",
                              lambda r: "Holm")
        r = lauf("auswerten", antw)
        self.assertEqual(r.returncode, 0, r.stdout)
        open(antw, "w").write("Blindtest ausstehend – Unteragent ohne Agent-Werkzeug\n")
        r = lauf("auswerten", antw)
        self.assertEqual(r.returncode, 1)
        self.assertIn("ausstehend", r.stdout)


    def test_diagramm_und_pfeil_sind_p0_hufeisen_p1(self):
        lauf("vorbereiten", self.routen, self.bt, "--seed", "1")
        texte = {"a": "Was ist das: eine Treppe\nErinnert an: 1. Stufenfunktion 2. Signaldiagramm 3. H",
                 "b": "Was ist das: Pfeil auf Schienen\nErinnert an: 1. Play-Symbol 2. Weiter 3. Straße",
                 "c": "Was ist das: ein h in einer Schale\nErinnert an: 1. Hufeisen 2. Download-Symbol 3. Ständer"}
        antw = self.antworten(lambda r: texte[r], lambda r: "Holm")
        lauf("auswerten", antw)
        e = json.load(open(os.path.join(self.bt, "ergebnis.json")))
        s = {(t["route"], t["schwere"]) for t in e["treffer"]}
        self.assertIn(("a", "P0"), s)
        self.assertIn(("b", "P0"), s)
        self.assertEqual({t["schwere"] for t in e["treffer"] if t["route"] == "c"}, {"P1"})
        self.assertFalse(e["ok"])
        self.assertIn("Stufenfunktion", {t["regel"] for t in e["treffer"] if t["route"] == "a"})

    def test_soll_fehlt_ist_p1(self):
        lauf("vorbereiten", self.routen, self.bt)
        antw = self.antworten(lambda r: "Was ist das: ein Buchstabe h auf einem Bock\nErinnert an: 1. Ständer 2. Stempel 3. Klammer",
                              lambda r: "Holm")
        r = lauf("auswerten", antw)
        e = json.load(open(os.path.join(self.bt, "ergebnis.json")))
        idee = [t for t in e["treffer"] if t["regel"] == "Idee kommt nicht an"]
        self.assertEqual([t["route"] for t in idee], ["a"])          # nur Route a hat soll
        self.assertEqual(idee[0]["schwere"], "P1")
        self.assertTrue(e["ok"])                                      # P1 allein ist kein P0 …
        self.assertEqual(r.returncode, 0)
        self.assertIn("Blindtest P1", r.stdout)                       # … muss aber in routen.md beantwortet werden

    def test_wortmarke_anders_gelesen_ist_p0(self):
        lauf("vorbereiten", self.routen, self.bt)
        antw = self.antworten(lambda r: "Was ist das: Schwalbe\nErinnert an: 1. Vogel 2. Verbindung 3. Krawatte",
                              lambda r: "„Иolm“ – das H wirkt gespiegelt" if r == "b" else "HOLM")
        r = lauf("auswerten", antw)
        self.assertEqual(r.returncode, 1, r.stdout)
        e = json.load(open(os.path.join(self.bt, "ergebnis.json")))
        w = [t for t in e["treffer"] if t["regel"] == "Wortmarke"]
        self.assertEqual([(t["route"], t["schwere"], t["wort"]) for t in w], [("b", "P0", "Иolm")])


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


def _bt():
    import importlib.util
    spec = importlib.util.spec_from_file_location("bt", os.path.join(PLUGIN, "scripts", "blindtest.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _auswerten(runde, tmp_path):
    for n in ("antworten-1.md", "zuordnung.json"):
        shutil.copy(os.path.join(BSP, "blindtest", runde, n), tmp_path / n)
    return _bt().auswerten(str(tmp_path / "antworten-1.md"), os.path.join(PLUGIN, "wissen", "klischees.md"))


def test_runde5_falschtreffer_sind_keine_p0(tmp_path):
    """Echte Antworten Runde 5: B beschreibt die Bemaßung („Maßlinie mit Pfeilspitzen“, „Dach mit Endstrichen“),
    C nennt „Menü/Stapel-Symbol“ erst nach „Schubladen-Schrank“ – Soll vorn getroffen → höchstens P1."""
    e = _auswerten("r5", tmp_path)
    assert e["ok"] and e["p0"] == 0, e["treffer"]
    w = {(t["zeichen"], t["wort"]): t["schwere"] for t in e["treffer"]}
    assert ("zeichen-1", "pfeilspitzen") not in w          # Bestimmungswort im Kompositum zählt nicht
    assert ("zeichen-1", "klammern") not in w              # Sperrliste meint geschweifte Klammern { }
    assert w.get(("zeichen-1", "dach")) == "P1"            # nur in „Bei 64 px anders“
    assert w.get(("zeichen-1", "textcursor")) == "P1"      # Grundwort zählt, aber Soll vorn → Nebenlesart
    assert w.get(("zeichen-3", "menü")) == "P1"
    assert not [t for t in e["treffer"] if t["regel"] in ("Wortmarke", "Idee kommt nicht an")]


def test_runde4_echte_treffer_bleiben_p0(tmp_path):
    e = _auswerten("r4", tmp_path)
    p0 = {t["route"] for t in e["treffer"] if t["schwere"] == "P0"}
    assert p0 == {"a", "c"}, e["treffer"]                 # A Stufenfunktion (Assoziation), C Pfeil (Was ist das)
    assert {t["schwere"] for t in e["treffer"] if t["route"] == "b"} == {"P1"}   # Hufeisen/Ablage
