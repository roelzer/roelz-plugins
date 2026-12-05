"""Tests für scripts/blindtest.py (Kritik Runde 3: C las sich bei 32 px als Haus, das Prüfskript meldete nichts)."""

import json
import os
import shutil
import subprocess
import tempfile
import importlib.util
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))
SKRIPT = os.path.join(PLUGIN, "scripts", "blindtest.py")
BSP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beispiele")


def lauf(*args):
    return subprocess.run(["python3", SKRIPT, *args], capture_output=True, text=True)


# Ohne die Python-Pakete cairosvg und Pillow (SVG → PNG) sauber überspringen statt abbrechen (Audit 05.12.2026).
# Auf GitHub installiert der Prüflauf beide (.github/workflows/pruefen.yml).
BILDPAKETE = all(importlib.util.find_spec(m) for m in ("cairosvg", "PIL"))


@unittest.skipUnless(BILDPAKETE, "cairosvg/Pillow fehlen (pip install cairosvg pillow)")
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
    spec = importlib.util.spec_from_file_location("bt", os.path.join(PLUGIN, "scripts", "blindtest.py"))
    bt = importlib.util.module_from_spec(spec); spec.loader.exec_module(bt)
    kl = os.path.join(PLUGIN, "wissen", "klischees.md")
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


def test_runde5_echte_lesarten_bleiben_sichtbar(tmp_path):
    """Echte Antworten Runde 5, ausgewertet mit der Regel 0.5.1 (Kritik Runde 5: die Regel 0.5.0 war an genau diesen
    Antworten geeicht und senkte „Textcursor“ und „Menü“). B: Textcursor/I-Balken = Sperrliste → P0, „Gekritzel“ →
    unlesbar. C: Menü/Karteikarten nur in Assoziation 2 → P1, Aktenschrank P1, unlesbar (Wörter + „Sicher: niedrig“) → P0.
    Echte Falschtreffer bleiben draußen bzw. gesenkt: „Pfeilspitzen“ einer Maßlinie, „Dach“ nur bei 64 px."""
    e = _auswerten("r5", tmp_path)
    assert not e["ok"] and e["p0"] > 0
    w = {(t["zeichen"], t["wort"]): t["schwere"] for t in e["treffer"]}
    assert w.get(("zeichen-1", "textcursor")) == "P0"
    assert w.get(("zeichen-1", "i-balken")) == "P0"
    assert ("zeichen-1", "pfeilspitzen") not in w           # HARMLOS: Maßlinie im selben Satz
    assert ("zeichen-1", "klammern") not in w               # Sperrliste meint geschweifte Klammern { }
    assert w.get(("zeichen-1", "dach")) == "P1"             # nur bei 64 px, Soll vorn als ganzes Wort („Bemaßungs-“)
    unl = {t["zeichen"]: t["schwere"] for t in e["treffer"] if t["regel"] == "Unlesbar klein"}
    assert unl.get("zeichen-1") == "P1"                     # „Gekritzel“, Sicher: mittel
    assert unl.get("zeichen-3") == "P0"                     # „kaum erkennbar, Klötze“ + „Sicher: niedrig“
    assert w.get(("zeichen-3", "menü")) in ("P0", "P1")
    assert w.get(("zeichen-3", "aktenschrank")) in ("P0", "P1")
    assert w.get(("zeichen-3", "karteikarten")) in ("P0", "P1")
    assert w.get(("zeichen-2", "zickzack")) == "P1"         # A: nur bei 64 px, Soll „Treppe“ vorn
    # roh: alle Treffer ohne Senkung – Menü und Dach dort P0
    roh = {(t["zeichen"], t["wort"]): t["schwere"] for t in e["roh"]}
    assert roh[("zeichen-3", "menü")] == "P0" and roh[("zeichen-1", "dach")] == "P0"
    assert e["p0_roh"] > e["p0"]
    assert len(e["regelversion"]) == 16
    assert not [t for t in e["treffer"] if t["regel"] in ("Wortmarke", "Idee kommt nicht an")]


def _text(tmp_path, block, soll, art="zeichen"):
    (tmp_path / "zuordnung.json").write_text(json.dumps([{"zeichen": "%s-1" % art, "art": art, "route": "a", "soll": soll,
                                                          "name": "Holm"}]), encoding="utf-8")
    (tmp_path / "antworten-1.md").write_text("## %s-1\n%s\n" % (art, block), encoding="utf-8")
    return _bt().auswerten(str(tmp_path / "antworten-1.md"), os.path.join(PLUGIN, "wissen", "klischees.md"))


def test_falle_in_was_ist_das_nie_gesenkt(tmp_path):
    """Lücken-Test des Kritikers (k5/bt): „Was ist das: Ein Warndreieck“ + „1. Treppe“ ergab 0.5.0 nur P1."""
    e = _text(tmp_path, "Was ist das: Ein Warndreieck.\nErinnert an: 1. Treppe 2. Verkehrszeichen 3. Pyramide\nSicher: hoch",
              ["Treppe", "Stufe"])
    w = {t["wort"]: t["schwere"] for t in e["treffer"]}
    assert w["warndreieck"] == "P0" and not e["ok"]
    assert w["verkehrszeichen"] == "P1"                     # Assoziation 2, Soll in Assoziation 1 → Nebenlesart
    e = _text(tmp_path, "Was ist das: Ein Ordner-Icon, vielleicht ein Schrank\nErinnert an: 1. Schrank 2. Kiste 3. Box",
              ["Schrank"])
    assert {t["wort"]: t["schwere"] for t in e["treffer"]}["ordner-icon"] == "P0"


def test_falle_in_assoziation1_nie_gesenkt_und_neben_nur_mit_soll(tmp_path):
    e = _text(tmp_path, "Was ist das: eine Treppe\nErinnert an: 1. Pfeil 2. Stufe 3. Leiter", ["Treppe"])
    assert {t["wort"]: t["schwere"] for t in e["treffer"]}["pfeil"] == "P0"
    e = _text(tmp_path, "Was ist das: ein Buchstabe H\nErinnert an: 1. Zaun 2. Leiter 3. Tor\nBei 64 px anders: ein Dach",
              ["Treppe"])                                    # Soll nicht vorn → auch bei 64 px keine Senkung
    assert {t["wort"]: t["schwere"] for t in e["treffer"]}["dach"] == "P0"


def test_soll_als_ganzes_wort_oder_grundwort(tmp_path):
    bt = _bt()
    m, _ = bt.regeln(os.path.join(PLUGIN, "wissen", "klischees.md"))
    assert bt.soll_treffer(["Schrank"], "ein Schubladenschrank", m)
    assert bt.soll_treffer(["Schrank"], "Schubladen-Schrank", m)
    assert not bt.soll_treffer(["Schrank"], "ein Aktenschrank", m)        # Falle/Ausschluss, Büro-Lesart
    assert not bt.soll_treffer(["Schrank"], "Schaltschrank", m)
    assert not bt.soll_treffer(["Maß"], "ein Maßband", m)                 # Bestimmungswort
    assert not bt.soll_treffer(["Treppe"], "Treppenfunktion", m)
    assert bt.soll_treffer(["Maß", "Bemaßung"], "rote Bemaßungs- oder Zirkelklammer", m)
    # Aktenschrank vorn hebt nichts: Menü in Assoziation 2 bleibt P0, Idee kommt nicht an
    e = _text(tmp_path, "Was ist das: ein Aktenschrank\nErinnert an: 1. Büro 2. Menü 3. Regal", ["Schrank", "Küche"])
    w = {t["wort"]: t["schwere"] for t in e["treffer"]}
    assert w["menü"] == "P0" and w["aktenschrank"] == "P1"
    assert "Idee kommt nicht an" in {t["regel"] for t in e["treffer"]}


def test_erstes_glied_zaehlt_ausser_harmlos(tmp_path):
    bt = _bt()
    m, _ = bt.regeln(os.path.join(PLUGIN, "wissen", "klischees.md"))

    def fund(text):
        return {w for r, _r, _s in m for (_o, w, _st) in bt.fallen_finden(r, {"was": text, "assoz": [], "neben": ""})}
    assert "ordnerrücken" in fund("ein Ordnerrücken")
    assert "aktenordnerrücken" in fund("ein Aktenordnerrücken")
    assert "hausnummer" in fund("eine Hausnummer")
    assert "zickzack" in fund("ein H mit Zickzack")
    assert "karteikarten" in fund("gestapelte Karteikarten")
    assert "i-balken" in fund("ein I-Balken")
    assert "pfeilspitzen" in fund("drei Pfeilspitzen nach rechts")      # ohne Maß im Satz: Treffer
    assert not fund("eine Maßlinie mit Pfeilspitzen oben und unten")      # HARMLOS nur mit Maß/Bemaßung im Satz
    assert not fund("ein Gehäuse im Schatten")                            # Stamm mitten im Wort erst ab 5 Buchstaben


def test_unlesbar_klein(tmp_path):
    e = _text(tmp_path, "Was ist das: eine Treppe\nErinnert an: 1. Stufe 2. Leiter 3. Regal\nSicher: niedrig", ["Treppe"])
    assert [(t["regel"], t["schwere"]) for t in e["treffer"]] == [("Unlesbar klein", "P1")] and e["ok"]
    e = _text(tmp_path, "Was ist das: eine Treppe, bei 32 px nur Gekritzel\nErinnert an: 1. Stufe\nSicher: niedrig",
              ["Treppe"])
    assert [(t["regel"], t["schwere"]) for t in e["treffer"]] == [("Unlesbar klein", "P0")] and not e["ok"]
    e = _text(tmp_path, "Was ist das: eine Treppe, kein Gekritzel\nErinnert an: 1. Stufe\nSicher: hoch", ["Treppe"])
    assert not e["treffer"]


def test_regelversion_haengt_an_skript_und_klischees(tmp_path):
    bt = _bt()
    kl = os.path.join(PLUGIN, "wissen", "klischees.md")
    v = bt.regelversion(kl)
    kopie = tmp_path / "klischees.md"
    text = open(kl, encoding="utf-8").read()
    kopie.write_text(text.replace("## KI-Merkmale", "## KI-Merkmale\nNeue Zeile außerhalb.\n"), encoding="utf-8")
    assert bt.regelversion(str(kopie)) == v                  # andere Abschnitte ändern nichts
    kopie.write_text(text.replace("| glocke | Glocke | P1 |", "| glocke | Glocke | P0 |"), encoding="utf-8")
    assert bt.regelversion(str(kopie)) != v
    r = lauf("regelversion")
    assert r.stdout.strip() == v


def test_runde4_echte_treffer_bleiben_p0(tmp_path):
    e = _auswerten("r4", tmp_path)
    p0 = {t["route"] for t in e["treffer"] if t["schwere"] == "P0"}
    assert p0 == {"a", "c"}, e["treffer"]                 # A Stufenfunktion (Assoziation), C Pfeil (Was ist das)
    assert {t["schwere"] for t in e["treffer"] if t["route"] == "b"} == {"P1"}   # Hufeisen/Ablage
