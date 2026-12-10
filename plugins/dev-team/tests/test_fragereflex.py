"""Stop-Hook gegen den Fragereflex: „Soll ich das Team/den Kritiker ansetzen?“ wird einmal zurückgeschickt.

Herkunft: Einsatz vom 10.12.2026 (Messfall evals/team-einsetzen-statt-fragen).
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import naechste_schritte as n  # noqa: E402

LANG = "Das Team steht zur Verfügung: Kritiker, Rechercheur und Rat. " * 4


class Fragereflex(unittest.TestCase):
    def test_erlaubnisfragen_zum_einsatz_werden_erkannt(self):
        for schluss in ("Soll ich es auf das Dokument ansetzen, zum Beispiel den Kritiker für eine Prüfung aus Sicht des GF?",
                        "Mein Vorschlag: erst der Kritiker, dann der Rechercheur. Soll ich so starten?",
                        "Beide liefern je einen Bericht. Sag mir, ob ich das so starte.",
                        "Möchtest du, dass ich den Rat dazu befrage?"):
            self.assertTrue(n.fragt_ob_einsetzen(LANG + schluss), schluss)

    def test_freigaben_und_andere_fragen_bleiben_erlaubt(self):
        for schluss in ("Soll ich die alte Datenbank löschen?",
                        "Der Pull Request ist grün. Soll ich veröffentlichen?",
                        "Das kostet 20 € im Monat. Soll ich das Konto anlegen?",
                        "Der Kritiker prüft jetzt das Dokument, Ergebnis gegen 14:20 Uhr.",
                        "Welche Farbe gefällt dir besser, blau oder grün?"):
            self.assertFalse(n.fragt_ob_einsetzen(LANG + schluss), schluss)

    def test_review_befunde_zu_breit_und_zu_frueh(self):
        # Reviewer 10.12.2026: „Server starten“ ist keine Einsatz-Frage; Freigabe-Wort aus älterem Text hebt nicht auf.
        self.assertFalse(n.fragt_ob_einsetzen("Der Build ist durch. " * 10 + "Soll ich den Server starten?"))
        text = "Die Kosten liegen bei null. Der Bericht ist da. Soll ich den Kritiker darauf ansetzen?"
        self.assertTrue(n.fragt_ob_einsetzen(LANG + text))
        self.assertTrue(n.fragt_ob_einsetzen(LANG + "Verkauf und Vertrieb sind beschrieben. Soll ich den Rat fragen?"))

    def test_angebot_mit_ja_dann_wird_erkannt(self):
        schluss = "Nächste Schritte:\n1. **Kritiker auf die Zusammenfassung** (ca. 5 Min.)\n\nSagen Sie einfach „ja“, dann starte ich Nr. 1."
        self.assertTrue(n.fragt_ob_einsetzen(LANG + schluss))

    def transkript(self, ordner, mit_agent):
        pfad = os.path.join(ordner, "t.jsonl")
        zeilen = [{"message": {"role": "user", "content": "Steht das Team zur Verfügung?"}}]
        if mit_agent:
            zeilen.append({"message": {"role": "assistant", "content": [{"type": "tool_use", "name": "Agent", "input": {}}]}})
            zeilen.append({"message": {"role": "user", "content": [{"type": "tool_result", "content": "Befunde"}]}})
        with open(pfad, "w", encoding="utf-8") as f:
            f.write("\n".join(json.dumps(z) for z in zeilen))
        return pfad

    def test_nach_agentenlauf_sind_vorschlaege_folgearbeit(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(n.agent_in_diesem_zug({"transcript_path": self.transkript(d, True)}))
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(n.agent_in_diesem_zug({"transcript_path": self.transkript(d, False)}))
        self.assertFalse(n.agent_in_diesem_zug({}))

    def test_alte_frage_weiter_oben_zaehlt_nicht(self):
        text = "Soll ich den Kritiker ansetzen? Ich habe entschieden: ja. " + "Er hat drei Punkte gefunden. " * 30
        self.assertFalse(n.fragt_ob_einsetzen(text))

    def hook(self, eingabe):
        with tempfile.TemporaryDirectory() as projekt:
            env = dict(os.environ, CLAUDE_PLUGIN_ROOT=PLUGIN, CLAUDE_PROJECT_DIR=projekt)
            aus = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "durchlauf.sh")], input=json.dumps(eingabe),
                                 capture_output=True, text=True, env=env, cwd=projekt, timeout=20)
        return aus.stdout.strip()

    def test_stop_hook_blockiert_einmal(self):
        frage = LANG + "Soll ich den Kritiker darauf ansetzen?"
        aus = self.hook({"last_assistant_message": frage})
        self.assertEqual(json.loads(aus)["decision"], "block")
        self.assertIn("entscheidest du", json.loads(aus)["reason"])
        self.assertEqual(self.hook({"last_assistant_message": frage, "stop_hook_active": True}), "")


if __name__ == "__main__":
    unittest.main()
