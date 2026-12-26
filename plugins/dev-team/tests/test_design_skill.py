"""Design-Skill: KI-Look-Prüfung (scripts/ki_look.mjs) und Abschluss-Sperre (fach/design/hooks/abschluss.mjs)."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

P = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOOK = os.path.join(P, "scripts", "ki_look.mjs")
HUELLE = os.path.join(P, "scripts", "fach-sperren.sh")


def schreibe(pfad, text="x"):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


class Basis(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="design-")

    def tearDown(self):
        shutil.rmtree(self.d)

    def pfad(self, *t):
        return os.path.join(self.d, *t)


class KiLook(Basis):
    def look(self, html):
        schreibe(self.pfad("s", "index.html"), html)
        r = subprocess.run(["node", LOOK, self.pfad("s"), self.pfad("e.json")], capture_output=True, text=True)
        if r.returncode == 2 and "Playwright fehlt" in r.stderr:
            self.skipTest("ohne Playwright")
        return r

    def test_ki_look_wird_gefunden(self):
        r = self.look("<!doctype html><style>body{font-family:Inter;background:linear-gradient(#7c3aed,#a855f7)}</style>"
                      "<h1>🚀 Willkommen</h1><p>Text</p>")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        for wort in ("Inter", "Lila-Verlauf", "Emoji"):
            self.assertIn(wort, r.stdout)
        self.assertGreaterEqual(json.load(open(self.pfad("e.json")))["p0"], 3)

    def test_eigene_gestaltung_ist_frei(self):
        r = self.look("<!doctype html><style>body{font-family:Overpass;background:#e8edeb;color:#12302a}h1{font-size:64px}</style>"
                      "<h1>Heute</h1><p>Text</p>")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_kaputter_bildverweis_bricht_nicht_ab(self):
        r = self.look('<h1 style="font-family:Georgia">Hallo</h1><img src="100%.png">')
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_fremde_adresse_wird_nicht_geoeffnet(self):
        r = subprocess.run(["node", LOOK, "https://example.org", self.pfad("e.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertFalse(os.path.exists(self.pfad("e.json")))


class Abschluss(Basis):
    def stopp(self, **mehr):
        r = subprocess.run(["bash", HUELLE, "stopp"], input=json.dumps({"cwd": self.d, **mehr}), cwd=self.d,
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PLUGIN_ROOT": P})
        return json.loads(r.stdout)["reason"] if r.stdout.strip() else ""

    def fertig(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        schreibe(self.pfad("design", "vorbilder", "a", "v.png"))
        for n in "abc":
            schreibe(self.pfad("design", "richtungen", n + ".html"))
        schreibe(self.pfad("design", "ki-look.json"), '{"p0": 0}')

    def test_nur_ein_entwurf_blockiert(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        grund = self.stopp()
        for wort in ("Vorbilder", "drei Richtungen", "KI-Look"):
            self.assertIn(wort, grund)

    def test_vollstaendig_ist_frei(self):
        self.fertig()
        self.assertEqual(self.stopp(), "")

    def test_startvorlage_ersetzt_richtungen_nicht_den_ki_look(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        schreibe(self.pfad("design", "vorlage.md"), "foto")
        grund = self.stopp()
        self.assertIn("KI-Look", grund)
        self.assertNotIn("Richtungen", grund)
        schreibe(self.pfad("design", "vorlage.md"), "keine Vorlage passt, Foto fehlt")
        self.assertIn("Richtungen", self.stopp())
        schreibe(self.pfad("design", "vorlage.md"), "foto\n")
        schreibe(self.pfad("design", "ki-look.json"), '{"p0": 0}')
        self.assertEqual(self.stopp(), "")

    def test_startvorlagen_ohne_fremde_server_und_ki_look(self):
        start = os.path.join(P, "wissen", "design", "start")
        for v in ("material", "foto", "karte", "leitwarte", "modell"):
            for datei in ("index.html", "stil.css"):
                self.assertNotRegex(open(os.path.join(start, v, datei), encoding="utf-8").read(), r"https?://")
            r = subprocess.run(["node", LOOK, os.path.join(start, v), self.pfad(v + ".json")], capture_output=True, text=True)
            if r.returncode == 2 and "Playwright fehlt" in r.stderr:
                self.skipTest("ohne Playwright")
            self.assertEqual(r.returncode, 0, v + r.stdout + r.stderr)

    def test_offene_ki_merkmale_blockieren(self):
        self.fertig()
        schreibe(self.pfad("design", "ki-look.json"), '{"p0": 2}')
        self.assertIn("2 KI-Merkmal", self.stopp())

    def test_aenderung_nach_der_pruefung_blockiert(self):
        self.fertig()
        os.utime(self.pfad("design", "ki-look.json"), (os.path.getmtime(self.pfad("design", "ki-look.json")) - 60,) * 2)
        self.assertIn("nach der letzten Änderung", self.stopp())

    def test_alter_entwurf_und_zweiter_stopp_sind_frei(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        self.assertEqual(self.stopp(stop_hook_active=True), "")
        alt = os.path.getmtime(self.pfad("design", "referenz", "index.html")) - 7 * 3600
        os.utime(self.pfad("design", "referenz", "index.html"), (alt, alt))
        self.assertEqual(self.stopp(), "")

    def test_frisch_geklonter_alter_entwurf_ist_frei(self):
        schreibe(self.pfad("design", "referenz", "index.html"))
        def git(*a, **e):
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.org", *a], cwd=self.d, check=True,
                           capture_output=True, env={**os.environ, **e})
        git("init", "-q")
        self.assertIn("Vorbilder", self.stopp())  # noch nicht eingetragen: neuer Entwurf
        git("add", "-A")
        git("commit", "-qm", "alt", GIT_AUTHOR_DATE="2026-01-05T10:00:00", GIT_COMMITTER_DATE="2026-01-05T10:00:00")
        self.assertEqual(self.stopp(), "")


if __name__ == "__main__":
    unittest.main()
