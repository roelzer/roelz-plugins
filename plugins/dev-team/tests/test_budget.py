"""Tests für den Kostenwächter (scripts/budget.py, aufgerufen aus agenten-log.sh). Ohne KI.
Ausführen:
    python3 -m pytest -q plugins/dev-team/tests/test_budget.py
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPTE = os.path.join(PLUGIN, "scripts")
LOG = os.path.join(SKRIPTE, "agenten-log.sh")
sys.path.insert(0, SKRIPTE)
import budget  # noqa: E402


class Kostenwaechter(unittest.TestCase):
    def setUp(self):
        self.p = tempfile.mkdtemp(prefix="budget-")
        os.makedirs(os.path.join(self.p, "docs"))
        os.makedirs(os.path.join(self.p, ".claude"))
        os.makedirs(os.path.join(self.p, ".dev-team"))
        self.einstellungen({"agentenlaeufe_max": 25})

    def tearDown(self):
        shutil.rmtree(self.p, ignore_errors=True)

    def einstellungen(self, daten):
        with open(os.path.join(self.p, ".claude", "dev-team.json"), "w", encoding="utf-8") as f:
            f.write(daten if isinstance(daten, str) else json.dumps(daten))

    def starts(self, n, ts=None, agent="tester"):
        ts = int(ts or time.time())
        with open(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"), "a", encoding="utf-8") as f:
            for _ in range(n):
                f.write(json.dumps({"ereignis": "start", "ts": ts, "agent": agent}) + "\n")

    def anzahl_starts(self):
        with open(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"), encoding="utf-8") as f:
            return sum('"ereignis":"start"' in z.replace(" ", "") for z in f)

    def start(self, rolle="dev-team:tester"):
        eingabe = {"tool_name": "Agent", "tool_input": {"subagent_type": rolle, "description": "Paket P1"}}
        r = subprocess.run(["bash", LOG, "start"], input=json.dumps(eingabe), text=True, capture_output=True,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=self.p))
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    # --- Stufen genau wie verlangt: 19 / 20 / 25 Starts bei max 25 ---
    def test_stufen_19_20_25_im_zaehler(self):
        for n, stufe in ((19, 0), (20, 80), (25, 100)):
            shutil.rmtree(os.path.join(self.p, ".dev-team"))
            os.makedirs(os.path.join(self.p, ".dev-team"))
            self.starts(n)
            gezaehlt, _, _ = budget.laeufe(self.p, int(time.time()) - 3600)
            self.assertEqual(gezaehlt, n)
            self.assertEqual(budget.meldung(gezaehlt, 25, "tester")[0], stufe, n)

    def test_hook_19_20_25_starts(self):
        # Vorher 18/19/24 Starts, der Hook trägt den neuen ein → 19/20/25.
        for vorher, erwartet in ((18, ""), (19, "80 %"), (24, "Budget erreicht")):
            shutil.rmtree(os.path.join(self.p, ".dev-team"))
            os.makedirs(os.path.join(self.p, ".dev-team"))
            self.starts(vorher)
            aus = self.start()
            self.assertEqual(self.anzahl_starts(), vorher + 1)
            if erwartet:
                d = json.loads(aus)
                self.assertIn(erwartet, d["hookSpecificOutput"]["additionalContext"])
                self.assertIn("Agentenlauf %d von 25" % (vorher + 1), aus)
            else:
                self.assertEqual(aus.strip(), "")
        self.assertIn("herunterstufen", aus)
        self.assertIn("Simon fragen", aus)

    def test_ueber_budget_nur_pflichtpruefer(self):
        self.starts(25)
        aus = json.loads(self.start("dev-team:tester"))
        self.assertEqual(aus["hookSpecificOutput"]["permissionDecision"], "deny")
        self.assertEqual(self.anzahl_starts(), 25)   # gesperrter Start wird nicht gezählt
        self.assertIn("⛔ | tester | Budget verbraucht", open(os.path.join(self.p, "docs", "AGENTEN_LOG.md")).read())
        for rolle in ("dev-team:reviewer", "sicherheitspruefer", "dev-team-reviewer"):
            aus = json.loads(self.start(rolle))
            self.assertNotIn("permissionDecision", aus["hookSpecificOutput"])
            self.assertIn("über dem Budget", aus["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.anzahl_starts(), 28)

    # --- Woher das Budget kommt ---
    def test_fehlender_eintrag_gibt_standard(self):
        self.einstellungen({"testbefehl": "npm test"})
        self.assertEqual(budget.budget(self.p)[0], 25)
        self.einstellungen({"besetzung": "voll"})
        self.assertEqual(budget.budget(self.p)[0], 60)
        self.einstellungen({"agentenlaeufe_max": "werkzeug"})
        self.assertEqual(budget.budget(self.p)[0], 4)
        self.einstellungen({"agentenlaeufe_max": 0})
        self.assertEqual(budget.budget(self.p)[0], 25)

    def test_auftragsbudget_hat_vorrang_und_zaehlt_ab_dann(self):
        self.starts(30, ts=time.time() - 600)   # früherer Auftrag
        with open(os.path.join(self.p, ".dev-team", "budget"), "w") as f:
            f.write("4\n")
        self.assertEqual(budget.budget(self.p)[0], 4)
        self.starts(3)
        self.assertIn("Agentenlauf 4 von 4", self.start())
        self.assertIn("deny", self.start())
        self.assertIn("Verbrauch: 4 von 4 Agentenläufen", budget.bericht(self.p))

    def test_ohne_budgetdatei_nur_letzte_12_stunden(self):
        self.starts(40, ts=time.time() - 13 * 3600)
        self.starts(2)
        self.assertEqual(self.start().strip(), "")

    def test_merken_aus_dem_auftrag(self):
        text = budget.merken(self.p, "Bau mit dem Dev-Team ein kleines Werkzeug. Budget: höchstens 4 Agentenläufe.")
        self.assertIn("höchstens 4 Agentenläufe", text)
        self.assertEqual(open(os.path.join(self.p, ".dev-team", "budget")).read().strip(), "4")
        self.assertIsNone(budget.merken(self.p, "Bau ein Werkzeug mit 4 Spalten."))
        eingabe = {"prompt": "Maximal 7 Agentenläufe bitte", "cwd": self.p}
        r = subprocess.run([sys.executable, os.path.join(SKRIPTE, "entwurf_zuerst.py")], input=json.dumps(eingabe),
                           text=True, capture_output=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=self.p))
        self.assertIn("höchstens 7", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"])

    # --- Nie ein Absturz ---
    def test_kaputte_dateien_kein_absturz(self):
        with open(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"), "w") as f:
            f.write('{"ereignis":"start","ts":\n\x00kaputt\n[1,2]\n{"ereignis":"start","ts":"x"}\n')
        self.einstellungen("{kein json")
        with open(os.path.join(self.p, ".dev-team", "budget"), "wb") as f:
            f.write(b"\xff\xfe viel")
        self.assertEqual(self.start().strip(), "")
        self.assertEqual(budget.budget(self.p)[0], 25)
        self.assertIn("Verbrauch: 1 von 25", budget.bericht(self.p))

    def test_ohne_dev_team_projekt_nichts(self):
        os.remove(os.path.join(self.p, ".claude", "dev-team.json"))
        self.starts(100)
        self.assertEqual(self.start().strip(), "")

    # --- Einstellungen und Schranke ---
    def test_einstellungen_tragen_standard_ein(self):
        for groesse, zahl in ((None, 25), ("werkzeug", 4), ("gross", 60)):
            d = tempfile.mkdtemp()
            try:
                befehl = [sys.executable, os.path.join(SKRIPTE, "einstellungen.py"), "--anlegen", "--ordner", d]
                subprocess.run(befehl + (["--groesse", groesse] if groesse else []), check=True, capture_output=True)
                with open(os.path.join(d, ".claude", "dev-team.json")) as f:
                    self.assertEqual(json.load(f)["agentenlaeufe_max"], zahl)
            finally:
                shutil.rmtree(d)

    def test_einstellungen_besetzung_kunde(self):
        # Kurzwort aus dem Auftrag: besetzung eintragen, Budget dann gross (wie budget.py für kunde/voll)
        for extra, zahl in ((["--besetzung", "kunde"], 60), (["--besetzung", "kunde", "--groesse", "app"], 25)):
            d = tempfile.mkdtemp()
            try:
                subprocess.run([sys.executable, os.path.join(SKRIPTE, "einstellungen.py"), "--anlegen", "--ordner", d]
                               + extra, check=True, capture_output=True)
                with open(os.path.join(d, ".claude", "dev-team.json")) as f:
                    daten = json.load(f)
                self.assertEqual(daten["besetzung"], "kunde")
                self.assertEqual(daten["agentenlaeufe_max"], zahl)
            finally:
                shutil.rmtree(d)

    def test_schranke_senken_frei_erhoehen_nicht(self):
        from schranke.teamkonfig import nur_verschaerft
        self.assertTrue(nur_verschaerft('{"agentenlaeufe_max": 25}', '{"agentenlaeufe_max": 10}'))
        self.assertTrue(nur_verschaerft('{}', '{"agentenlaeufe_max": "werkzeug"}'))
        self.assertFalse(nur_verschaerft('{"agentenlaeufe_max": 25}', '{"agentenlaeufe_max": 60}'))
        self.assertFalse(nur_verschaerft('{}', '{"agentenlaeufe_max": 100}'))


if __name__ == "__main__":
    unittest.main()
