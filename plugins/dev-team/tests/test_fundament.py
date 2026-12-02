"""Tests für das Fundament (3.26): Deploy-Sperre, Autonom-Vorlage, Versionsprüfung."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import deploy_sperre  # noqa: E402
import versionspruefung  # noqa: E402

MERGE = os.path.join(PLUGIN, "scripts", "settings_zusammenfuehren.py")
AUTONOM = os.path.join(PLUGIN, "vorlagen", "benutzer-autonom.json")


def git(d, *a):
    subprocess.run(["git", "-C", d, *a], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t"})


class DeploySperre(unittest.TestCase):
    def projekt(self, dev_team=True):
        d = tempfile.mkdtemp()
        git(d, "init", "-q")
        if dev_team:
            os.makedirs(os.path.join(d, ".claude"))
            with open(os.path.join(d, ".claude", "dev-team.json"), "w") as f:
                f.write("{}")
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("x")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "start")
        return d

    def kopf(self, d):
        return subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()

    def test_ohne_deploy_frei(self):
        self.assertIsNone(deploy_sperre.pruefen("npm test", self.projekt()))

    def test_ohne_nachweis_gesperrt(self):
        self.assertIn("Schranke", deploy_sperre.pruefen("npx wrangler deploy", self.projekt()))

    def test_mit_nachweis_frei(self):
        d = self.projekt()
        os.makedirs(os.path.join(d, ".dev-team", "schranke-ok"))
        open(os.path.join(d, ".dev-team", "schranke-ok", self.kopf(d)), "w").close()
        self.assertIsNone(deploy_sperre.pruefen("npx wrangler pages deploy site --project-name x", d))

    def test_ungespeichertes_gesperrt(self):
        d = self.projekt()
        os.makedirs(os.path.join(d, ".dev-team", "schranke-ok"))
        open(os.path.join(d, ".dev-team", "schranke-ok", self.kopf(d)), "w").close()
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("geändert")
        self.assertIn("ungespeicherte", deploy_sperre.pruefen("wrangler deploy", d))

    def test_fremdes_projekt_unberuehrt(self):
        self.assertIsNone(deploy_sperre.pruefen("npx wrangler deploy", self.projekt(dev_team=False)))

    def test_andere_anbieter_erkannt(self):
        for b in ("vercel --prod", "netlify deploy --dir=dist --prod", "firebase deploy", "wrangler versions deploy"):
            self.assertTrue(deploy_sperre.DEPLOY.search(b), b)
        for b in ("vercel dev", "netlify deploy --dir=dist", "wrangler dev", "echo deploy"):
            self.assertFalse(deploy_sperre.DEPLOY.search(b), b)

    def test_hook_exit_2(self):
        d = self.projekt()
        daten = json.dumps({"tool_name": "Bash", "tool_input": {"command": "npx wrangler deploy"}, "cwd": d})
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "deploy_sperre.py")], input=daten,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Deploy-Sperre", r.stderr)


class AutonomVorlage(unittest.TestCase):
    def test_zusammenfuehren(self):
        d = tempfile.mkdtemp()
        ziel = os.path.join(d, ".claude", "settings.json")
        os.makedirs(os.path.dirname(ziel))
        alt = {"permissions": {"allow": ["Bash(npm test)"], "deny": ["Read(**/.env)"]},
               "autoMode": {"environment": ["Eigenes: x"]}}
        with open(ziel, "w") as f:
            json.dump(alt, f)
        r = subprocess.run([sys.executable, MERGE, "--vorlage", AUTONOM, "--ziel", ziel, "--schreiben", "--test"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        neu = json.load(open(ziel))
        self.assertEqual(neu["permissions"]["defaultMode"], "auto")
        self.assertIn("Bash(npm test)", neu["permissions"]["allow"])
        self.assertIn("Bash(npx wrangler deploy)", neu["permissions"]["allow"])
        self.assertIn("Bash(wrangler delete *)", neu["permissions"]["deny"])
        self.assertIn("Read(**/.env)", neu["permissions"]["deny"])
        self.assertEqual(neu["autoMode"]["environment"][0], "$defaults")
        self.assertIn("Eigenes: x", neu["autoMode"]["environment"])
        self.assertEqual(neu["autoMode"]["allow"].count("$defaults"), 1)

    def test_eigener_modus_bleibt(self):
        d = tempfile.mkdtemp()
        ziel = os.path.join(d, ".claude", "settings.json")
        os.makedirs(os.path.dirname(ziel))
        with open(ziel, "w") as f:
            json.dump({"permissions": {"defaultMode": "acceptEdits"}}, f)
        subprocess.run([sys.executable, MERGE, "--vorlage", AUTONOM, "--ziel", ziel, "--schreiben", "--test"],
                       capture_output=True, text=True)
        self.assertEqual(json.load(open(ziel))["permissions"]["defaultMode"], "acceptEdits")

    def test_nicht_ins_projekt(self):
        d = tempfile.mkdtemp()
        ziel = os.path.join(d, ".claude", "settings.json")
        r = subprocess.run([sys.executable, MERGE, "--vorlage", AUTONOM, "--ziel", ziel, "--schreiben"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(os.path.exists(ziel))


class Versionspruefung(unittest.TestCase):
    def test_warnt_bei_veraltetem_claude(self):
        home = tempfile.mkdtemp()
        with mock.patch.object(versionspruefung, "SPEICHER", os.path.join(home, "v.json")), \
                mock.patch.object(versionspruefung, "holen",
                                  side_effect=lambda url, zeit=4: json.dumps({"version": "9.9.9"})), \
                mock.patch.object(versionspruefung, "claude_lokal", return_value=("2.1.1", "/usr/bin/claude")), \
                mock.patch("sys.argv", ["x", PLUGIN, "--sofort"]), \
                mock.patch("builtins.print") as p:
            versionspruefung.main()
        text = " ".join(str(c.args[0]) for c in p.call_args_list)
        self.assertIn("Claude Code ist veraltet", text)
        self.assertIn("claude update", text)
        self.assertIn("Dev-Team ist veraltet", text)

    def test_still_wenn_aktuell(self):
        home = tempfile.mkdtemp()
        with mock.patch.object(versionspruefung, "SPEICHER", os.path.join(home, "v.json")), \
                mock.patch.object(versionspruefung, "holen", side_effect=lambda url, zeit=4: json.dumps({"version": "0.0.1"})), \
                mock.patch.object(versionspruefung, "claude_lokal", return_value=("2.1.1", "/usr/bin/claude")), \
                mock.patch("sys.argv", ["x", PLUGIN, "--sofort"]), \
                mock.patch("builtins.print") as p:
            versionspruefung.main()
        self.assertEqual(p.call_count, 0)

    def test_winget_befehl(self):
        self.assertTrue(versionspruefung.winget_installation(r"C:\Users\s\AppData\Local\Microsoft\WinGet\Links\claude.exe"))


if __name__ == "__main__":
    unittest.main()
