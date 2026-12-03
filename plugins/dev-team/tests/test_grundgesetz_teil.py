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


if __name__ == "__main__":
    unittest.main()
