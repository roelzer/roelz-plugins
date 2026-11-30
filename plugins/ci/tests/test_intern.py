"""Tests für scripts/intern.mjs: Kundenseiten ohne interne Sätze (Kritik c2: „Simon war nicht erreichbar“)."""

import os
import subprocess
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def pruefe(html):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "seite.html")
    open(p, "w", encoding="utf-8").write(html)
    return subprocess.run(["node", os.path.join(PLUGIN, "scripts", "intern.mjs"), p], capture_output=True, text=True)


class Intern(unittest.TestCase):
    def test_interne_saetze_gefunden(self):
        for satz in ("Simon war nicht erreichbar, der Name ist gesetzt.", "Aus dem Training c1.",
                     "Selbstprüfung: A zeigen", "Prüfung logo_pruefen ohne P0"):
            r = pruefe("<main><p>%s</p></main>" % satz)
            self.assertEqual(r.returncode, 1, satz)
            self.assertIn("interner Satz", r.stdout)

    def test_kundensaetze_frei(self):
        r = pruefe("<style>.Training{}</style><main><h1>Drei Wege für die Schreinerei</h1>"
                   "<p>Der Name ist ein Platzhalter-Vorschlag. Die Agentur zeigt drei Routen.</p></main>")
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main()
