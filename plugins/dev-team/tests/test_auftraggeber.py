"""Name des Auftraggebers einstellbar (scripts/auftraggeber.py, Einstellung DEV_TEAM_AUFTRAGGEBER).

Ohne Einstellung bleibt alles wie bisher. Mit Einstellung kommt ein Satz in den Kontext (Sitzungsstart und jeder
Agent), und die Freigabe-Zeilen gelten zusätzlich mit genau diesem Namen – nie mit irgendeinem anderen."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import auftraggeber  # noqa: E402
import deploy_sperre  # noqa: E402
from schranke import befunde  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_befunde import ROT, Projekt  # noqa: E402

VAR = auftraggeber.VARIABLE


def ohne_var():
    return {k: v for k, v in os.environ.items() if k != VAR}


class Name(unittest.TestCase):
    def test_ohne_einstellung_nichts(self):
        self.assertIsNone(auftraggeber.name({}))
        self.assertEqual(auftraggeber.kontext_satz({}), "")
        self.assertEqual(auftraggeber.namen_muster({}), "Simon")

    def test_simon_eingestellt_wie_bisher(self):
        self.assertEqual(auftraggeber.kontext_satz({VAR: "simon"}), "")
        self.assertEqual(auftraggeber.namen_muster({VAR: "Simon"}), "Simon")

    def test_name_im_satz(self):
        satz = auftraggeber.kontext_satz({VAR: "Anna"})
        self.assertIn("Auftraggeber: Anna.", satz)
        self.assertIn("„Simon“", satz)

    def test_bereinigt(self):
        self.assertEqual(auftraggeber.name({VAR: '  Jörg-Peter "x"; rm -rf / '}), "Jörg-Peter x rm -rf")
        self.assertEqual(auftraggeber.name({VAR: ".*"}), None)
        self.assertEqual(len(auftraggeber.name({VAR: "A" * 100})), 40)

    def test_muster_wortwoertlich(self):
        import re
        m = re.compile(r"^%s:" % auftraggeber.namen_muster({VAR: "A.B"}))
        self.assertTrue(m.match("A.B: x"))
        self.assertFalse(m.match("AxB: x"))
        self.assertTrue(m.match("Simon: x"))


class Hooks(unittest.TestCase):
    def lauf(self, skript, umgebung, eingabe="{}"):
        projekt = tempfile.mkdtemp()
        env = {**ohne_var(), "CLAUDE_PLUGIN_ROOT": PLUGIN, "CLAUDE_PROJECT_DIR": projekt, "HOME": tempfile.mkdtemp(),
               "CLAUDE_CODE_REMOTE": "", **umgebung}
        return subprocess.run(["bash", os.path.join(PLUGIN, "scripts", skript)], input=eingabe, env=env,
                              capture_output=True, text=True, timeout=60, cwd=projekt).stdout

    def test_sitzungsstart_ohne_einstellung_unveraendert(self):
        self.assertNotIn("Auftraggeber", self.lauf("sitzungsstart.sh", {}))

    def test_sitzungsstart_mit_name(self):
        aus = self.lauf("sitzungsstart.sh", {VAR: "Anna"})
        self.assertIn("## Auftraggeber", aus)
        self.assertIn("Auftraggeber: Anna.", aus)

    def test_agent_kontext_mit_name_ist_json(self):
        aus = self.lauf("agent-kontext.sh", {VAR: "Anna"})
        kontext = json.loads(aus)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Auftraggeber: Anna.", kontext)
        ohne = json.loads(self.lauf("agent-kontext.sh", {}))["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("Auftraggeber", ohne)


class Veroeffentlichen(unittest.TestCase):
    """Die Sperre bleibt gleich streng: grüne Prüfung nötig, Satz nur von Simon oder genau dem eingestellten Namen."""

    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.arbeit = os.path.join(self.d, "website", "x", "arbeit")
        os.makedirs(os.path.join(self.d, "website", "x", "site"))
        with open(os.path.join(self.d, "website", "x", "site", "index.html"), "w") as f:
            f.write("<h1>x</h1>")
        time.sleep(0.05)
        self.schreibe("pruefung/pruefung.json", '{"befunde": []}')

    def schreibe(self, rel, inhalt):
        pfad = os.path.join(self.arbeit, rel)
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(inhalt)

    def urteil(self):
        u = deploy_sperre.entscheiden({"tool_name": "Bash", "tool_input": {"command": "npx wrangler deploy"},
                                       "cwd": self.d})
        return u[0] if u else None

    def test_name_gilt_nur_wenn_eingestellt(self):
        self.schreibe("veroeffentlichen.md", "Anna: „stell sie online“\n")
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(VAR, None)
            self.assertEqual(self.urteil(), "ask")
        with mock.patch.dict(os.environ, {VAR: "Anna"}):
            self.assertEqual(self.urteil(), "allow")
        with mock.patch.dict(os.environ, {VAR: "Bernd"}):
            self.assertEqual(self.urteil(), "ask")

    def test_simon_gilt_weiter_und_frage_nennt_namen(self):
        self.schreibe("veroeffentlichen.md", "Simon: „stell sie online“\n")
        with mock.patch.dict(os.environ, {VAR: "Anna"}):
            self.assertEqual(self.urteil(), "allow")
        os.remove(os.path.join(self.arbeit, "veroeffentlichen.md"))
        with mock.patch.dict(os.environ, {VAR: "Anna"}):
            u = deploy_sperre.entscheiden({"tool_name": "Bash", "tool_input": {"command": "npx wrangler deploy"},
                                           "cwd": self.d})
            self.assertEqual(u[0], "ask")
            self.assertIn("Anna, willst du", u[1])

    def test_ohne_gruene_pruefung_bleibt_gesperrt(self):
        self.schreibe("veroeffentlichen.md", "Anna: „stell sie online“\n")
        self.schreibe("pruefung/pruefung.json", '{"befunde": [{"schwere": "P0", "fehler": "W9", "text": "x"}]}')
        with mock.patch.dict(os.environ, {VAR: "Anna"}):
            self.assertEqual(self.urteil(), "deny")


class BefundFreigabe(Projekt):
    def test_freigabe_mit_eingestelltem_namen(self):
        name = self.bericht(ROT)
        self.schreibe(".claude/freigaben.md", "| 2026-12-06 | befund | %s | Anna: „Das darf so bleiben.“ |\n" % name)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(VAR, None)
            self.assertEqual(len(self.offen()), 1)
        with mock.patch.dict(os.environ, {VAR: "Anna"}):
            self.assertEqual(self.offen(), [])
        with mock.patch.dict(os.environ, {VAR: "Bernd"}):
            self.assertEqual(len(self.offen()), 1)


if __name__ == "__main__":
    unittest.main()
