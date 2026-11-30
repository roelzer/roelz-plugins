"""Tests für scripts/intern.mjs: Kundenseiten ohne interne Sätze (Kritik c2: „Simon war nicht erreichbar“)."""

import os
import subprocess
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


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

    def test_wettbewerb_nur_mit_bildblatt(self):
        satz = "<main><p>Ein Werkstattzeichen, das Wettbewerber nicht tragen.</p></main>"
        r = pruefe(satz)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("Wettbewerbsbehauptung", r.stdout)
        self.assertEqual(pruefe(satz, wettbewerb=True).returncode, 0)

    def test_kundensaetze_frei(self):
        r = pruefe("<style>.Training{}</style><main><h1>Drei Wege für die Schreinerei</h1>"
                   "<p>Der Name ist ein Platzhalter-Vorschlag. Die Agentur zeigt drei Routen.</p>"
                   "<p>Geprüft: klein lesbar, einfarbig nutzbar. Markenrecherche folgt vor der Freigabe.</p>"
                   "<p>Massivholz statt Furnier, gebaut für dieses Haus. Worauf achten: Laien kennen das Zeichen nicht.</p></main>")
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
