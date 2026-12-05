"""Tests für scripts/intern.mjs: Kundenseiten ohne interne Sätze (Kritik c2: „Simon war nicht erreichbar“)."""

import os
import subprocess
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fach", "ci"))


def pruefe(html, wettbewerb=False):
    d = tempfile.mkdtemp()
    if wettbewerb:
        os.makedirs(os.path.join(d, "arbeit", "wettbewerb"))
        open(os.path.join(d, "arbeit", "wettbewerb", "blatt.png"), "wb").write(b"x")
    os.makedirs(os.path.join(d, "arbeit", "routen"), exist_ok=True)
    p = os.path.join(d, "arbeit", "routen", "seite.html")
    open(p, "w", encoding="utf-8").write(html)
    return subprocess.run(["node", os.path.join(PLUGIN, "scripts", "intern.mjs"), p], capture_output=True, text=True)


class Intern(unittest.TestCase):
    def test_interne_saetze_gefunden(self):
        for satz in ("Simon war nicht erreichbar, der Name ist gesetzt.", "Aus dem Training c1.",
                     "Selbstprüfung: A zeigen", "Prüfung logo_pruefen ohne P0"):
            r = pruefe("<main><p>%s</p></main>" % satz)
            self.assertEqual(r.returncode, 1, satz)
            self.assertIn("interner Satz", r.stdout)

    def test_kritik_runde2_saetze(self):
        # Wörtlich von der Holzmann-Routen-Seite Runde 2 (Kritik: Prüfvokabeln, Bau-Historie, Arbeitsanweisungen)
        for satz in ("Markentausch-Test: Passt nur zu einem Treppenbauer mit H. Knapp bestanden.",
                     "Ein echtes Werkstattzeichen. Bestanden.",
                     "Drei statt vier Bretter, keine Fußklötzchen.",
                     "Das Zeichen ist jetzt einfach genug für die Stickerei.",
                     "In Runde 2 nachgebessert.",
                     "Die Vorrecherche bitte am eigenen Rechner nachholen (etwa 10 Minuten).",
                     "16-px-Test: bestanden",
                     "Prüfskript ohne Befund."):
            r = pruefe("<main><p>%s</p></main>" % satz)
            self.assertEqual(r.returncode, 1, satz)

    def test_selbsturteile_kritik_runde3(self):
        # Kritik Runde 3: „Geprüft: klein lesbar, einfarbig nutzbar.“ stand dreimal auf der Kundenseite – Selbsturteil
        for satz in ("Geprüft: klein lesbar, einfarbig nutzbar.", "Getestet: funktioniert auch einfarbig.",
                     "Das Zeichen ist klein lesbar und sicher erkennbar.", "Das Zeichen trägt bei 16 px.",
                     "Funktioniert einfarbig und als Stempel.", "Lesbar ab 24 px.", "Voll stick­tauglich und drucktauglich.",
                     "Geprüft und gut lesbar."):
            r = pruefe("<main><p>%s</p></main>" % satz)
            self.assertEqual(r.returncode, 1, satz)
            self.assertIn("Selbsturteil", r.stdout, satz)
        frei = pruefe("<main><p>Das Wort soll auch auf dem Lieferschein lesbar sein. Wer es liest, erkennt die Werkzeichnung.</p>"
                      "<p>So sieht es bei 16, 32 und 64 Pixeln aus, einfarbig und negativ.</p></main>")
        self.assertEqual(frei.returncode, 0, frei.stdout)

    def test_wettbewerb_nur_mit_bildblatt(self):
        satz = "<main><p>Ein Werkstattzeichen, das Wettbewerber nicht tragen.</p></main>"
        r = pruefe(satz)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Wettbewerbsbehauptung", r.stdout)
        self.assertEqual(pruefe(satz, wettbewerb=True).returncode, 0)

    def test_kundensaetze_frei(self):
        r = pruefe("<style>.Training{}</style><main><h1>Drei Wege für die Schreinerei</h1>"
                   "<p>Der Name ist ein Platzhalter-Vorschlag. Die Agentur zeigt drei Routen.</p>"
                   "<p>16, 32 und 64 Pixel, einfarbig und negativ. Markenrecherche folgt vor der Freigabe.</p>"
                   "<p>Massivholz statt Furnier, gebaut für dieses Haus. Worauf achten: Laien kennen das Zeichen nicht.</p></main>")
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()


class BlindtestStand(unittest.TestCase):
    """0.5.0: handy_pruefen.mjs meldet fehlenden/ausstehenden Blindtest und P0 bei vorhandenen Routen (intern.mjs)."""

    def stand(self, ergebnis=None):
        import json
        import time
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "arbeit", "routen", "a", "logo"))
        open(os.path.join(d, "arbeit", "routen", "a", "logo", "logo-zeichen.svg"), "w").write("<svg/>")
        if ergebnis is not None:
            os.makedirs(os.path.join(d, "arbeit", "blindtest"))
            ergebnis.setdefault("zeit", time.time() + 2)
            json.dump(ergebnis, open(os.path.join(d, "arbeit", "blindtest", "ergebnis.json"), "w"))
        seite = os.path.join(d, "arbeit", "routen", "routen.html")
        js = ("import {blindtestStand} from %s; console.log(JSON.stringify(blindtestStand(%s)));"
              % (json.dumps("file://" + os.path.join(PLUGIN, "scripts", "intern.mjs")), json.dumps(seite)))
        r = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True)
        return json.loads(r.stdout)

    def test_stand(self):
        self.assertIn("fehlt", self.stand()[0])
        self.assertIn("ausstehend", self.stand({"ausstehend": True})[0])
        self.assertIn("älter", self.stand({"zeit": 1, "treffer": []})[0])
        self.assertEqual(self.stand({"treffer": [{"route": "a", "wort": "hufeisen", "schwere": "P1"}]}), [])
        self.assertIn("Route a", self.stand({"treffer": [{"route": "a", "wort": "pfeil", "schwere": "P0"}]})[0])
        self.assertEqual(self.stand({"treffer": [{"route": "c", "wort": "pfeil", "schwere": "P0"}]}), [])   # c verworfen
