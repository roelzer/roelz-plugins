"""Tests für scripts/uhrzeit.py: Uhrzeit bei Simon (Europe/Berlin) in jeder Nachricht.

Herkunft: Einsatz vom 10.12.2026 – „fertig gegen 14 Uhr“, als es bei Simon schon 13:23 war (Cloud-Uhr in UTC).
"""
import datetime as dt
import json
import os
import subprocess
import sys
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import uhrzeit  # noqa: E402

UTC = dt.timezone.utc


class Uhrzeit(unittest.TestCase):
    def test_winterzeit_eine_stunde_vor_utc(self):
        self.assertIn("13:23 Uhr (MEZ", uhrzeit.hinweis(dt.datetime(2026, 12, 10, 12, 23, tzinfo=UTC)))

    def test_sommerzeit_zwei_stunden_vor_utc(self):
        self.assertIn("14:00 Uhr (MESZ", uhrzeit.hinweis(dt.datetime(2026, 7, 1, 12, 0, tzinfo=UTC)))

    def test_umstellung_maerz_und_oktober(self):
        # 2026: Sommerzeit ab So 29.03. 01:00 UTC bis So 25.10. 01:00 UTC
        self.assertIn("01:59 Uhr (MEZ", uhrzeit.hinweis(dt.datetime(2026, 3, 29, 0, 59, tzinfo=UTC)))
        self.assertIn("03:00 Uhr (MESZ", uhrzeit.hinweis(dt.datetime(2026, 3, 29, 1, 0, tzinfo=UTC)))
        self.assertIn("02:59 Uhr (MESZ", uhrzeit.hinweis(dt.datetime(2026, 10, 25, 0, 59, tzinfo=UTC)))
        self.assertIn("02:00 Uhr (MEZ", uhrzeit.hinweis(dt.datetime(2026, 10, 25, 1, 0, tzinfo=UTC)))

    def test_datumswechsel_und_wochentag(self):
        self.assertIn("Fr 01.01.2027, 00:30 Uhr", uhrzeit.hinweis(dt.datetime(2026, 12, 31, 23, 30, tzinfo=UTC)))

    def test_stimmt_mit_zeitzonen_datenbank_ueberein(self):
        try:
            from zoneinfo import ZoneInfo
            berlin = ZoneInfo("Europe/Berlin")
        except Exception:
            self.skipTest("keine Zeitzonen-Datenbank")
        t = dt.datetime(2024, 1, 1, tzinfo=UTC)
        while t.year < 2031:
            ort, _ = uhrzeit.berlin(t)
            self.assertEqual(ort, t.astimezone(berlin).replace(tzinfo=None), t)
            t += dt.timedelta(hours=7)

    def test_hook_eingetragen_und_gibt_hinweis_aus(self):
        with open(os.path.join(PLUGIN, "hooks", "hooks.json"), encoding="utf-8") as f:
            hooks = json.load(f)["hooks"]
        befehle = [h["command"] for e in hooks["UserPromptSubmit"] for h in e["hooks"]]
        self.assertTrue(any("uhrzeit.py" in b for b in befehle))
        aus = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "uhrzeit.py")], input="{}",
                             capture_output=True, text=True, timeout=10)
        self.assertEqual(aus.returncode, 0)
        self.assertRegex(aus.stdout, r"^Uhrzeit bei Simon: \w\w \d\d\.\d\d\.\d{4}, \d\d:\d\d Uhr \(MES?Z, Europe/Berlin\)")

    def test_kern_nennt_berliner_zeit_und_kein_ansetzen_fragen(self):
        with open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8") as f:
            kern = f.read()
        self.assertIn("Europe/Berlin", kern)
        self.assertIn("nie „Soll ich … ansetzen?“", kern)


if __name__ == "__main__":
    unittest.main()


class CloudRueckfall(unittest.TestCase):
    """Projekte ohne installiertes Plugin laden das Dev-Team über .claude/dev-team-start.sh – auch dort die Uhrzeit."""

    def test_vorlage_ruft_uhrzeit_bei_jeder_nachricht(self):
        with open(os.path.join(PLUGIN, "vorlagen", "projekt-settings.json"), encoding="utf-8") as f:
            befehle = [h["command"] for e in json.load(f)["hooks"]["UserPromptSubmit"] for h in e["hooks"]]
        self.assertTrue(any(b.endswith(" uhrzeit") for b in befehle), befehle)

    def test_startskript_gibt_uhrzeit_aus(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            scripts = os.path.join(tmp, "cache", "roelz-plugins", "plugins", "dev-team", "scripts")
            os.makedirs(scripts)
            os.symlink(os.path.join(PLUGIN, "scripts", "uhrzeit.py"), os.path.join(scripts, "uhrzeit.py"))
            os.makedirs(os.path.join(tmp, "home"))
            umg = dict(os.environ, HOME=os.path.join(tmp, "home"), XDG_CACHE_HOME=os.path.join(tmp, "cache"),
                       CLAUDE_PROJECT_DIR=tmp)
            aus = subprocess.run(["bash", os.path.join(PLUGIN, "vorlagen", "projekt-dev-team-start.sh"), "uhrzeit"],
                                 input="{}", capture_output=True, text=True, env=umg, timeout=10)
        self.assertEqual(aus.returncode, 0)
        self.assertIn("Uhrzeit bei Simon", aus.stdout)

    def test_startskript_still_wenn_plugin_installiert(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, ".claude", "plugins"))
            with open(os.path.join(tmp, ".claude", "plugins", "installed_plugins.json"), "w") as f:
                f.write('{"plugins": {"dev-team@roelz-plugins": []}}')
            umg = dict(os.environ, HOME=tmp, XDG_CACHE_HOME=os.path.join(tmp, "cache"), CLAUDE_PROJECT_DIR=tmp)
            aus = subprocess.run(["bash", os.path.join(PLUGIN, "vorlagen", "projekt-dev-team-start.sh"), "uhrzeit"],
                                 input="{}", capture_output=True, text=True, env=umg, timeout=10)
        self.assertEqual((aus.returncode, aus.stdout), (0, ""))
