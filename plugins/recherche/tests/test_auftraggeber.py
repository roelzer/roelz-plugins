# Sitzungsstart-Satz zum Auftraggeber (scripts/auftraggeber.sh / .py): ohne Einstellung still.
import os
import subprocess
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def lauf(wert=None):
    env = {k: v for k, v in os.environ.items() if k != "DEV_TEAM_AUFTRAGGEBER"}
    env["CLAUDE_PLUGIN_ROOT"] = PLUGIN
    if wert is not None:
        env["DEV_TEAM_AUFTRAGGEBER"] = wert
    return subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "auftraggeber.sh")], input="{}", env=env,
                          capture_output=True, text=True, timeout=30)


class Auftraggeber(unittest.TestCase):
    def test_ohne_einstellung_still(self):
        r = lauf()
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertEqual(lauf("Simon").stdout, "")

    def test_mit_name(self):
        r = lauf("Anna")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Auftraggeber: Anna.", r.stdout)


if __name__ == "__main__":
    unittest.main()
