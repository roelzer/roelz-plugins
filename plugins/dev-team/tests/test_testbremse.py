"""Testbremse (scripts/testbremse.py): volle Testsuite auf unverändertem Stand gesperrt, Hinweise bei Wiederholung
und langer Ausgabe, Auswahl einzelner Tests nie gebremst. Ohne KI, ohne Netz."""
import json
import shutil
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import testbremse  # noqa: E402


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class VolleSuite(unittest.TestCase):
    def test_erkennt_gesamtaufrufe(self):
        for b in ("python3 -m pytest -q tests", "pytest", "npm test", "npm run test", "pnpm test -- --silent",
                  "python3 -m unittest discover -s tests -t .", "go test ./...", "cargo test", "dotnet test",
                  "cd app && npm test 2>&1 | tail -n 40", "CI=1 pytest -q"):
            self.assertTrue(testbremse.ist_volle_suite(b), b)

    def test_auswahl_ist_nie_voll(self):
        for b in ("pytest tests/test_rechner.py", "pytest -k rabatt", "pytest tests/test_a.py::test_b",
                  "python3 -m pytest --lf", "npm test -- rechner", "npm test -- -t rabatt", "go test -run Rabatt ./...",
                  "cargo test rabatt", "dotnet test --filter Rabatt", "python3 -m unittest discover -p 'test_r*.py'",
                  "ls tests", "git status", "echo test"):
            self.assertFalse(testbremse.ist_volle_suite(b), b)

    def test_konfigurierter_testbefehl(self):
        self.assertTrue(testbremse.ist_volle_suite("bash run_tests.sh", "bash run_tests.sh"))
        self.assertFalse(testbremse.ist_volle_suite("bash run_tests.sh rechner", "bash run_tests.sh"))


class Bremse(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = self.tmp.name
        git(self.p, "init", "-q")
        git(self.p, "config", "user.email", "t@t")
        git(self.p, "config", "user.name", "t")
        with open(os.path.join(self.p, "a.py"), "w") as f:
            f.write("x = 1\n")
        git(self.p, "add", ".")
        git(self.p, "commit", "-qm", "start")

    def tearDown(self):
        self.tmp.cleanup()

    def test_zweiter_lauf_auf_gleichem_stand_gesperrt(self):
        art, _ = testbremse.entscheide("pytest -q", self.p)
        self.assertIsNone(art)
        art, text = testbremse.entscheide("pytest -q", self.p)
        self.assertEqual(art, "sperren")
        self.assertIn("schon auf genau diesem Stand", text)

    def test_nach_aenderung_erlaubt_mit_hinweis(self):
        testbremse.entscheide("pytest -q", self.p)
        with open(os.path.join(self.p, "a.py"), "w") as f:
            f.write("x = 2\n")
        art, text = testbremse.entscheide("pytest -q", self.p)
        self.assertEqual(art, "hinweis")
        self.assertIn("2. volle Testlauf", text)
        self.assertIn("betroffenen Tests", text)

    def test_neue_datei_zaehlt_als_aenderung(self):
        testbremse.entscheide("pytest -q", self.p)
        with open(os.path.join(self.p, "neu.py"), "w") as f:
            f.write("y = 1\n")
        art, _ = testbremse.entscheide("pytest -q", self.p)
        self.assertNotEqual(art, "sperren")

    def test_anderer_agent_darf_selbst_testen(self):
        testbremse.entscheide("pytest -q", self.p, wer="s1/haupt")
        art, _ = testbremse.entscheide("pytest -q", self.p, wer="s1/reviewer-abc")
        self.assertIsNone(art)
        art, _ = testbremse.entscheide("pytest -q", self.p, wer="s1/reviewer-abc")
        self.assertEqual(art, "sperren")

    def test_hook_trennt_agenten(self):
        skript = os.path.join(PLUGIN, "scripts", "testbremse.sh")
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUGIN)
        haupt = json.dumps({"tool_input": {"command": "pytest -q"}, "cwd": self.p, "session_id": "s1"})
        agent = json.dumps({"tool_input": {"command": "pytest -q"}, "cwd": self.p, "session_id": "s1", "agent_id": "a7"})
        subprocess.run(["bash", skript], input=haupt, capture_output=True, text=True, env=env)
        r = subprocess.run(["bash", skript], input=agent, capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_erneut_schalter(self):
        testbremse.entscheide("pytest -q", self.p)
        art, _ = testbremse.entscheide("DEV_TEAM_TESTS_ERNEUT=1 pytest -q", self.p)
        self.assertNotEqual(art, "sperren")

    def test_erster_lauf_ohne_hinweis(self):
        art, _ = testbremse.entscheide("pytest", self.p)
        self.assertIsNone(art)

    def test_lange_ausgabe_hinweis_ab_zweitem_lauf(self):
        testbremse.entscheide("pytest", self.p)
        with open(os.path.join(self.p, "a.py"), "w") as f:
            f.write("x = 3\n")
        art, text = testbremse.entscheide("pytest", self.p)
        self.assertEqual(art, "hinweis")
        self.assertIn("kurz halten", text)

    def test_einzelne_tests_nie_gebremst(self):
        testbremse.entscheide("pytest -q", self.p)
        for _ in range(3):
            art, _ = testbremse.entscheide("pytest -q tests/test_a.py", self.p)
            self.assertIsNone(art)

    def test_merkt_nichts_im_projekt(self):
        testbremse.entscheide("pytest -q", self.p)
        r = subprocess.run(["git", "status", "--porcelain"], cwd=self.p, capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")

    def test_hook_aufruf(self):
        eingabe = json.dumps({"tool_input": {"command": "pytest -q"}, "cwd": self.p})
        skript = os.path.join(PLUGIN, "scripts", "testbremse.sh")
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUGIN)
        r1 = subprocess.run(["bash", skript], input=eingabe, capture_output=True, text=True, env=env)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        r2 = subprocess.run(["bash", skript], input=eingabe, capture_output=True, text=True, env=env)
        self.assertEqual(r2.returncode, 2)
        self.assertIn("Testbremse", r2.stderr)

    def test_cloud_rueckfallweg(self):
        # Ohne installiertes Plugin ruft .claude/settings.json die Testbremse über das Startskript auf (seit 3.69.1).
        vorlage = json.load(open(os.path.join(PLUGIN, "vorlagen", "projekt-settings.json"), encoding="utf-8"))
        befehle = [h["command"] for e in vorlage["hooks"]["PreToolUse"] if "Bash" in e["matcher"] for h in e["hooks"]]
        self.assertEqual(sum(b.endswith("dev-team-start.sh\" testbremse") for b in befehle), 1)
        with tempfile.TemporaryDirectory() as tmp:
            home, cache = os.path.join(tmp, "home"), os.path.join(tmp, "cache", "roelz-plugins", "plugins")
            os.makedirs(os.path.join(home, ".claude", "plugins"))
            os.makedirs(cache)
            os.symlink(PLUGIN, os.path.join(cache, "dev-team"))
            env = dict(os.environ, HOME=home, XDG_CACHE_HOME=os.path.join(tmp, "cache"), CLAUDE_PROJECT_DIR=self.p)
            env.pop("CLAUDE_PLUGIN_ROOT", None)
            eingabe = json.dumps({"tool_input": {"command": "pytest -q"}, "cwd": self.p, "session_id": "s"})
            skript = os.path.join(PLUGIN, "vorlagen", "projekt-dev-team-start.sh")
            r1 = subprocess.run(["bash", skript, "testbremse"], input=eingabe, capture_output=True, text=True, env=env)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            r2 = subprocess.run(["bash", skript, "testbremse"], input=eingabe, capture_output=True, text=True, env=env)
            self.assertEqual(r2.returncode, 2, r2.stderr)
            self.assertIn("Testbremse", r2.stderr)

    def test_fach_sperren_im_cloud_rueckfallweg(self):
        vorlage = json.load(open(os.path.join(PLUGIN, "vorlagen", "projekt-settings.json"), encoding="utf-8"))
        pre = [h["command"] for e in vorlage["hooks"]["PreToolUse"] for h in e["hooks"]]
        stopp = [h["command"] for e in vorlage["hooks"]["Stop"] for h in e["hooks"]]
        self.assertEqual(sum(b.endswith("dev-team-start.sh\" fach-sperren") for b in pre), 1)
        self.assertEqual(sum(b.endswith("dev-team-start.sh\" fach-stopp") for b in stopp), 1)
        if not shutil.which("node"):
            self.skipTest("node fehlt")
        with tempfile.TemporaryDirectory() as tmp:
            home, cache = os.path.join(tmp, "home"), os.path.join(tmp, "cache", "roelz-plugins", "plugins")
            os.makedirs(os.path.join(home, ".claude", "plugins"))
            os.makedirs(cache)
            # Kopie statt Link: Node löst Links auf, dann erkennt sperren.mjs seinen Direktaufruf nicht (echter Rückfallweg = Klon).
            shutil.copytree(PLUGIN, os.path.join(cache, "dev-team"), ignore=shutil.ignore_patterns("__pycache__", "tests", "evals", "node_modules"))
            env = dict(os.environ, HOME=home, XDG_CACHE_HOME=os.path.join(tmp, "cache"), CLAUDE_PROJECT_DIR=self.p)
            env.pop("CLAUDE_PLUGIN_ROOT", None)
            gesperrt = "npx " + "hyper" + "frames " + "pub" + "lish"  # Video-Sperre: kostet/lädt hoch
            eingabe = json.dumps({"tool_name": "Bash", "tool_input": {"command": gesperrt}, "cwd": self.p})
            skript = os.path.join(PLUGIN, "vorlagen", "projekt-dev-team-start.sh")
            r = subprocess.run(["bash", skript, "fach-sperren"], input=eingabe, capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('"permissionDecision":"deny"', r.stdout.replace(" ", ""))

    def test_kaputte_eingabe_laesst_durch(self):
        skript = os.path.join(PLUGIN, "scripts", "testbremse.sh")
        r = subprocess.run(["bash", skript], input="kein json pytest", capture_output=True, text=True,
                           env=dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUGIN))
        self.assertEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
