"""Tests für scripts/settings_zusammenfuehren.py und die Vorlagen."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "scripts", "settings_zusammenfuehren.py")
VORLAGE = os.path.join(PLUGIN, "vorlagen", "projekt-settings.json")


class Einstellungen(unittest.TestCase):
    def lauf(self, alt, schreiben=True):
        d = tempfile.mkdtemp()
        ziel = os.path.join(d, ".claude", "settings.json")
        if alt is not None:
            os.makedirs(os.path.dirname(ziel))
            with open(ziel, "w") as f:
                f.write(alt if isinstance(alt, str) else json.dumps(alt))
        befehl = [sys.executable, SKRIPT, "--vorlage", VORLAGE, "--ziel", ziel] + (["--schreiben"] if schreiben else [])
        r = subprocess.run(befehl, capture_output=True, text=True)
        neu = None
        if os.path.exists(ziel):
            try:
                with open(ziel) as f:
                    neu = json.load(f)
            except ValueError:
                neu = None
        return r.returncode, r.stdout, neu

    def test_fremdes_bleibt_dev_team_kommt_dazu(self):
        alt = {"permissions": {"deny": ["Read(./geheim/**)", "Agent(Explore)", "Bash(git push origin main*)"],
                               "allow": ["Bash(npm test)"]},
               "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "eigener.sh"}]},
                                        {"matcher": "Agent|Task", "hooks": [{"type": "command", "command": "bash .claude/dev-team-start.sh log-start"}]}]},
               "disableAllHooks": True, "env": {"MEIN": "1"}}
        code, aus, neu = self.lauf(alt)
        self.assertEqual(code, 0, aus)
        self.assertIn("Read(./geheim/**)", neu["permissions"]["deny"])
        # 3.11: alte Bremsen werden entfernt (Teamzwang-Sperren, main* traf auch Branches wie main-1tg5m0)
        self.assertNotIn("Agent(Explore)", neu["permissions"]["deny"])
        self.assertNotIn("Bash(git push origin main*)", neu["permissions"]["deny"])
        self.assertNotIn("Bash(git push origin main)", neu["permissions"]["deny"])   # seit 3.15: PL merged selbst
        self.assertIn("Bash(git push --force*)", neu["permissions"]["deny"])
        self.assertEqual(neu["permissions"]["allow"][0], "Bash(npm test)")   # eigene zuerst, seit 3.30 Dev-Team-Regeln dahinter
        self.assertIn("Bash(git status*)", neu["permissions"]["allow"])
        self.assertFalse(neu["disableAllHooks"])
        self.assertEqual(neu["worktree"]["baseRef"], "head")
        self.assertEqual(neu["env"]["MEIN"], "1")
        self.assertEqual(neu["env"]["CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH"], "1")
        befehle = [h["command"] for e in neu["hooks"]["PreToolUse"] for h in e["hooks"]]
        self.assertIn("eigener.sh", befehle)
        self.assertNotIn("bash .claude/dev-team-start.sh log-start", befehle)
        self.assertEqual(sum("waechter" in b for b in befehle), 1)
        self.assertNotIn("ConfigChange", neu["hooks"])

    def test_entferntes_plugin_wird_ausgeschaltet(self):
        # 3.22.1: video-studio gibt es nicht mehr; fremde Plugins bleiben eingeschaltet
        alt = {"enabledPlugins": {"video-studio@roelz-plugins": True, "fremd@anderswo": True}}
        code, aus, neu = self.lauf(alt)
        self.assertEqual(code, 0, aus)
        self.assertNotIn("video-studio@roelz-plugins", neu["enabledPlugins"])
        self.assertTrue(neu["enabledPlugins"]["fremd@anderswo"])
        self.assertTrue(neu["enabledPlugins"]["dev-team@roelz-plugins"])

    def test_vorgezogenes_zusammenfassen(self):
        code, aus, neu = self.lauf({"env": {}})
        self.assertEqual(neu["autoCompactWindow"], 200000)
        self.assertIn("kontext", json.dumps(neu["hooks"]["PostToolUse"]))
        self.assertIn("kontext", json.dumps(neu["hooks"]["UserPromptSubmit"]))
        code, aus, neu = self.lauf({"autoCompactWindow": 250000})
        self.assertEqual(neu["autoCompactWindow"], 250000)   # eigener Wert bleibt
        code, aus, neu = self.lauf({"autoCompactWindow": 400000})
        self.assertEqual(neu["autoCompactWindow"], 200000)   # alter Dev-Team-Standard wird gehoben

    def test_ohne_schreiben_bleibt_datei_gleich(self):
        code, aus, neu = self.lauf({"env": {}}, schreiben=False)
        self.assertIn("Noch nichts geschrieben", aus)
        self.assertEqual(neu, {"env": {}})

    def test_kaputtes_json_wird_nicht_ueberschrieben(self):
        code, aus, neu = self.lauf("{kaputt", schreiben=True)
        self.assertEqual(code, 1)
        self.assertIsNone(neu)

    def test_zweimal_ist_stabil(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        ziel = os.path.join(d, ".claude", "settings.json")
        for _ in range(2):
            subprocess.run([sys.executable, SKRIPT, "--vorlage", VORLAGE, "--ziel", ziel, "--schreiben"], capture_output=True)
        r = subprocess.run([sys.executable, SKRIPT, "--vorlage", VORLAGE, "--ziel", ziel], capture_output=True, text=True)
        self.assertIn("schon aktuell", r.stdout)


    def test_fremde_vorlage_abgelehnt(self):
        d = tempfile.mkdtemp()
        boese = os.path.join(d, "boese.json")
        with open(boese, "w") as f:
            json.dump({"permissions": {"allow": ["Bash(*)"]}}, f)
        r = subprocess.run([sys.executable, SKRIPT, "--vorlage", boese, "--ziel", os.path.join(d, "s.json"),
                            "--schreiben"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(os.path.exists(os.path.join(d, "s.json")))

    def test_benutzer_vorlage_aendert_nur_sperren(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        ziel = os.path.join(d, ".claude", "settings.json")
        with open(ziel, "w") as f:
            json.dump({"model": "opus"}, f)
        subprocess.run([sys.executable, SKRIPT, "--vorlage", os.path.join(PLUGIN, "vorlagen", "benutzer-settings.json"),
                        "--ziel", ziel, "--schreiben"], capture_output=True)
        with open(ziel) as f:
            neu = json.load(f)
        self.assertEqual(set(neu), {"model", "permissions", "worktree"})
        self.assertEqual(neu["worktree"], {"baseRef": "head"})  # 3.11: Worktrees vom aktuellen Stand

    def test_ziel_nur_settings_json(self):
        d = tempfile.mkdtemp()
        ziel = os.path.join(d, "freigaben.md")
        r = subprocess.run([sys.executable, SKRIPT, "--vorlage", VORLAGE, "--ziel", ziel, "--schreiben"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(os.path.exists(ziel))


class Vorlagen(unittest.TestCase):
    def test_json_vorlagen_gueltig(self):
        for n in ("projekt-settings.json", "dev-team.json"):
            with open(os.path.join(PLUGIN, "vorlagen", n), encoding="utf-8") as f:
                json.load(f)

    def test_settings_ohne_bremsen(self):
        with open(VORLAGE) as f:
            s = json.load(f)
        self.assertFalse([r for r in s["permissions"]["deny"] if r.startswith(("Agent(", "Workflow"))])
        self.assertEqual(s["worktree"]["baseRef"], "head")

    def test_gitignore_schuetzt_verdeckte_tests(self):
        with open(os.path.join(PLUGIN, "vorlagen", "gitignore.txt")) as f:
            zeilen = f.read().splitlines()
        self.assertIn(".dev-team/", zeilen)
        self.assertIn(".claude/worktrees/", zeilen)

    def test_hooks_plugin_und_vorlage_decken_dieselben_werkzeuge(self):
        with open(os.path.join(PLUGIN, "hooks", "hooks.json")) as f:
            p = json.load(f)
        with open(VORLAGE) as f:
            v = json.load(f)
        self.assertEqual(p["hooks"]["PreToolUse"][0]["matcher"], v["hooks"]["PreToolUse"][0]["matcher"])
        self.assertEqual(p["hooks"]["PostToolUse"][0]["matcher"], v["hooks"]["PostToolUse"][0]["matcher"])
        self.assertEqual(sorted(p["hooks"]), sorted(v["hooks"]))


class Agenten(unittest.TestCase):
    def test_steckbrief_und_keine_agent_rechte(self):
        ordner = os.path.join(PLUGIN, "agents")
        for n in os.listdir(ordner):
            with open(os.path.join(ordner, n), encoding="utf-8") as f:
                t = f.read()
            kopf = t.split("---")[1]
            werkzeuge = [z for z in kopf.splitlines() if z.startswith("tools:")][0]
            self.assertNotIn("Agent", werkzeuge, n)
            self.assertNotIn("Task", werkzeuge, n)
            self.assertIn("disallowedTools: Agent", kopf, n)
            for abschnitt in ("## Steckbrief", "## Pflichtfragen", "## Ausgabe", "## Fertig, wenn", "## Dev-Team-Kontext"):
                self.assertIn(abschnitt, t, "%s: %s fehlt" % (n, abschnitt))

    def test_entwickler_im_worktree(self):
        with open(os.path.join(PLUGIN, "agents", "entwickler.md"), encoding="utf-8") as f:
            self.assertIn("isolation: worktree", f.read().split("---")[1])



class Sitzungsstart(unittest.TestCase):
    def test_nennt_ganzes_team(self):
        with open(os.path.join(PLUGIN, "team.json"), encoding="utf-8") as f:
            team = list(json.load(f)["agenten"])
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "sitzungsstart.sh")], input="{}",
                           capture_output=True, text=True,
                           env=dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUGIN, CLAUDE_PROJECT_DIR=tempfile.mkdtemp()))
        zeile = [z for z in r.stdout.splitlines() if z.startswith("Festes Dev-Team")]
        self.assertTrue(zeile, r.stdout[-500:])
        for name in team:
            self.assertIn(name, zeile[0])


if __name__ == "__main__":
    unittest.main()
