"""Fertige Stile (wissen/design/stile/): vollständig, lesbarer Kontrast, austauschbar."""
import math
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

P = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P / "scripts"))
import holen as holen_modul  # noqa: E402
import stile  # noqa: E402

PFLICHT = "grund text leise linie flaeche held held-text akzent akzent-text dringend dringend-text rund rund-knopf titel schrift".split()


def rgb(wert):
    if wert.startswith("#"):
        h = wert[1:] if len(wert) == 7 else "".join(c * 2 for c in wert[1:])
        k = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in k]
    l, c, h = (float(x) for x in re.match(r"oklch\(([\d.]+)% ([\d.]+) ([\d.]+)", wert).groups())
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l /= 100
    x, y, z = ((l + .3963377774 * a + .2158037573 * b) ** 3, (l - .1055613458 * a - .0638541728 * b) ** 3, (l - .0894841775 * a - 1.291485548 * b) ** 3)
    return [min(1, max(0, v)) for v in (4.0767416621 * x - 3.3077115913 * y + .2309699292 * z,
                                       -1.2684380046 * x + 2.6097574011 * y - .3413193965 * z,
                                       -.0041960863 * x - .7034186147 * y + 1.707614701 * z)]


def kontrast(a, b):
    ha, hb = (sum(f * k for f, k in zip((.2126, .7152, .0722), rgb(w))) + .05 for w in (a, b))
    return max(ha, hb) / min(ha, hb)


def werte(stil):
    css = (stile.STILE / f"{stil}.css").read_text("utf-8")
    def block(wahl):
        m = re.search(re.escape(wahl) + r"\{(.*?)\}", css, re.S)
        return dict(re.findall(r"--([\w-]+):([^;}]+)", m.group(1))) if m else {}
    def loese(d):
        return {k: re.sub(r"var\(--([\w-]+)\)", lambda m: d[m.group(1)], v) for k, v in d.items()}
    grund = block(":root")
    return loese(grund), loese({**grund, **block(".held")}), loese({**grund, **block(".flaeche")})


class Stile(unittest.TestCase):
    def test_alle_stile_vollstaendig_und_beschrieben(self):
        tabelle = (stile.STILE / "stile.md").read_text("utf-8")
        self.assertGreaterEqual(len(stile.namen()), 10)
        for n in stile.namen():
            w = werte(n)[0]
            self.assertEqual([p for p in PFLICHT if p not in w], [], n)
            self.assertIn(f"| {n} |", tabelle)
            for s in stile.schriften(n):
                self.assertIn(f'"{s}"', w["titel"] + w["schrift"], n)

    def test_kontrast_reicht(self):
        schlecht = []
        for n in stile.namen():
            w, held, fl = werte(n)
            paare = [("Text", w["text"], w["grund"], 4.5), ("leise", w["leise"], w["grund"], 4.5), ("Knopf", w["akzent-text"], w["akzent"], 4.5),
                     ("Meldung", w["dringend-text"], w["dringend"], 4.5), ("Fläche", fl.get("flaeche-text", w["text"]), w["flaeche"], 4.5),
                     ("Fläche leise", fl["leise"], w["flaeche"], 4.5), ("Zahl auf Fläche", fl.get("zahl-farbe", w["akzent"]), w["flaeche"], 3),
                     ("Zahl", w.get("zahl-farbe", w["akzent"]), w["grund"], 3),
                     ("Held", w["held-text"], w["held"], 4.5), ("Held leise", held["leise"], w["held"], 4.5),
                     ("Held Zahl", held.get("zahl-farbe", w["akzent"]), w["held"], 3),
                     ("Held Knopf", w.get("held-knopf-text", w["akzent-text"]), w.get("held-knopf", w["akzent"]), 4.5)]
            schlecht += [f"{n} {t} {kontrast(a, b):.1f}" for t, a, b, m in paare if kontrast(a, b) < m]
        self.assertEqual(schlecht, [])

    def test_eine_seite_in_drei_stilen(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(holen_modul, "schrift", lambda n, z: {"css": [f"@font-face{{font-family:'{n}';src:url('x.woff2')}}"], "quelle": n}):
            seite = Path(d, "seite.html")
            seite.write_text('<link rel="stylesheet" href="stil-tafel.css"><h1>Heute</h1>', "utf-8")
            self.assertEqual(stile.main(["richtungen", str(seite), "tafel", "piste", "morgen"]), 0)
            self.assertIn("stil-morgen.css", Path(d, "c.html").read_text("utf-8"))
            self.assertIn("url('schriften/x.woff2')", Path(d, "stil-piste.css").read_text("utf-8"))
            self.assertTrue(os.path.exists(Path(d, "LIZENZ-hallmark.txt")))

    def test_ehrlich_bei_fehlern(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(stile.main(["holen", d, "gibtsnicht"]), 2)
            seite = Path(d, "s.html"); seite.write_text("<h1>x</h1>", "utf-8")
            self.assertEqual(stile.main(["richtungen", str(seite), "tafel"]), 2)
            with mock.patch.object(holen_modul, "schrift", lambda n, z: {"fehler": "kein Netz"}):
                self.assertEqual(stile.main(["holen", d, "tafel"]), 1)
            self.assertTrue(Path(d, "stil-tafel.css").exists())


if __name__ == "__main__":
    unittest.main()
