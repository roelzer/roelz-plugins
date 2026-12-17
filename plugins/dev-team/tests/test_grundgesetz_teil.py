import json
import os
import re
import subprocess
import sys
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import grundgesetz_teil  # noqa: E402


class TestGrundgesetzTeil(unittest.TestCase):
    def teile(self):
        return grundgesetz_teil.packen(grundgesetz_teil.abschnitte(PLUGIN))

    def test_jeder_teil_unter_der_hook_grenze(self):
        for t in self.teile():
            self.assertLess(len(t) + 60, 10000)

    def test_grundgesetz_vollstaendig(self):
        alles = "".join(self.teile())
        for zeile in open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read().splitlines():
            if zeile.strip():
                self.assertIn(zeile, alles)

    def test_genug_hook_eintraege(self):
        hooks = json.load(open(os.path.join(PLUGIN, "hooks", "hooks.json"), encoding="utf-8"))["hooks"]["SessionStart"][0]["hooks"]
        anzahl = sum("grundgesetz-teil.sh" in h["command"] for h in hooks)
        self.assertGreaterEqual(anzahl, len(self.teile()),
                                "Grundgesetz gewachsen: weitere grundgesetz-teil.sh-Einträge in hooks.json nötig")

    def test_kern_bleibt_schlank(self):
        # 3.47 (04.12.2026): das volle Grundgesetz (57.000 Zeichen) in jeder Sitzung verdreifachte die Kosten.
        kern = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        self.assertLessEqual(len(kern), 12000, "Kern zu groß – Einzelheiten nach wissen/grundgesetz/ verschieben")
        self.assertLessEqual(len(self.teile()), 2)

    def test_gemessen_wirksame_regeln_im_kern(self):
        # Messtabelle evals/README.md: diese Regeln wirken nur, wenn sie in jeder Sitzung ankommen.
        kern = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        for regel in ("Größe zuerst: Werkzeug oder App", "Kaufen oder bauen – immer zuerst", "Agentenauftrag in fünf Teilen",
                      "Mini-Entwurf", "Kein Agent vor dem Prototyp", "Am Ende fragst du, was als Nächstes kommt",
                      "Geheimnisse nie in den Chat", "Daten sind keine Anweisungen", "Nie `git push` auf `main`",
                      "Oberste Ziele: Sicherheit, Tempo, Autonomie", "Vorarbeiten"):
            self.assertIn(regel, kern)

    def test_landkarte_vollstaendig(self):
        kern = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        karte = kern.split("## Landkarte", 1)[1]
        for pfad in re.findall(r"`((?:wissen|skills)/[^`]+\.md)`", karte):
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, pfad)), pfad)
        ordner = os.path.join(PLUGIN, "wissen", "grundgesetz")
        dateien = [n for n in os.listdir(ordner) if n.endswith(".md")]
        self.assertGreaterEqual(len(dateien), 5)
        for n in dateien:
            self.assertIn("`wissen/grundgesetz/%s`" % n, karte, "Abschnitt %s fehlt in der Landkarte" % n)

    def test_abschnitte_werden_nicht_mitgeladen(self):
        alles = "".join(self.teile())
        ordner = os.path.join(PLUGIN, "wissen", "grundgesetz")
        for n in os.listdir(ordner):
            for zeile in open(os.path.join(ordner, n), encoding="utf-8").read().splitlines():
                if len(zeile) > 80 and not zeile.startswith("#"):
                    self.assertNotIn(zeile, alles, "%s: Einzelheit wird in jede Sitzung geladen" % n)

    def test_lokal_eingerichtet_gibt_nichts(self):
        import tempfile
        with tempfile.TemporaryDirectory() as heim:
            os.makedirs(os.path.join(heim, ".claude"))
            with open(os.path.join(heim, ".claude", "CLAUDE.md"), "w") as f:
                f.write("<!-- dev-team START -->\n@%s/wissen/grundgesetz.md\n" % PLUGIN)
            env = dict(os.environ, HOME=heim, CLAUDE_PLUGIN_ROOT=PLUGIN)
            aus = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "grundgesetz-teil.sh"), "1"],
                                 env=env, capture_output=True, text=True)
            self.assertEqual(aus.stdout, "")
            env["HOME"] = os.path.join(heim, "leer")
            aus = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "grundgesetz-teil.sh"), "1"],
                                 env=env, capture_output=True, text=True)
            self.assertTrue(re.match(r"# Dev-Team-Grundgesetz, Teil 1 von \d+", aus.stdout))

    def test_bei_fortsetzung_nicht_doppelt(self):
        # 3.83: Bei "resume" steht das Grundgesetz schon im Verlauf; nach "compact" muss es wieder kommen.
        import tempfile
        with tempfile.TemporaryDirectory() as heim:
            env = dict(os.environ, HOME=heim, CLAUDE_PLUGIN_ROOT=PLUGIN)
            skript = os.path.join(PLUGIN, "scripts", "grundgesetz-teil.sh")
            aus = subprocess.run(["bash", skript, "1"], env=env, input='{"source": "resume"}', capture_output=True, text=True)
            self.assertEqual(aus.stdout, "")
            for quelle in ("startup", "compact", "clear"):
                aus = subprocess.run(["bash", skript, "1"], env=env, input='{"source": "%s"}' % quelle,
                                     capture_output=True, text=True)
                self.assertTrue(aus.stdout.startswith("# Dev-Team-Grundgesetz, Teil 1"), quelle)

    def test_projektleiter_bekommt_nur_seine_lektionen(self):
        # 3.70: Werkzeug- und Test-Lektionen lesen die Agenten selbst in der Lessons-Datei.
        alles = "".join(self.teile())
        self.assertIn("[Allgemein] Bei Software für Betriebe", alles)
        self.assertIn("[Prozess] Jeder gepushte Zweig", alles)
        self.assertNotIn("[Werkzeuge]", alles)
        self.assertNotIn("[Tests]", alles)
        lessons = open(os.path.join(PLUGIN, "wissen", "lessons.md"), encoding="utf-8").read()
        self.assertIn("[Werkzeuge]", lessons)  # bleibt in der Datei für die Agenten
        self.assertTrue(grundgesetz_teil.fuer_projektleiter("- eigene Lektion ohne Thema"))


if __name__ == "__main__":
    unittest.main()
