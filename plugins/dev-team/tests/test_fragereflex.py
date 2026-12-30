"""Stop-Hook gegen den Fragereflex: „Soll ich das Team/den Kritiker ansetzen?“ wird einmal zurückgeschickt.

Herkunft: Einsatz vom 10.12.2026 (Messfall evals/team-einsetzen-statt-fragen).
"""
import json
import os
import shutil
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

    def zug(self, *aufrufe):
        """Eingabe des Stop-Hooks nach einem Zug mit diesen Werkzeugaufrufen (Name, Eingabe)."""
        ordner = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, ordner, True)
        zeilen = [{"message": {"role": "user", "content": "Was fehlt noch?"}}] + [
            {"message": {"role": "assistant", "content": [{"type": "tool_use", "name": n_, "input": e}]}} for n_, e in aufrufe]
        zeilen.append({"message": {"role": "assistant", "content": [{"type": "text", "text": "Antwort"}]}})
        pfad = os.path.join(ordner, "t.jsonl")
        with open(pfad, "w", encoding="utf-8") as f:
            f.write("\n".join(json.dumps(z) for z in zeilen))
        return {"transcript_path": pfad}

    def test_beratung_ohne_bau_wird_nicht_gekuerzt(self):
        # 30.12.2026: Das Wort „gebaut“ in einer Ideenliste löste „fass in Kurzform zusammen“ aus.
        fertig = "Das Formular ist fertig gebaut. Hier die Ideen dazu, jede mit Beispiel. " * 6
        lesen = ("Bash", {"command": "git log --oneline 2>/dev/null | head -5; ls -la"})
        self.assertEqual(self.hook(dict(self.zug(("Skill", {}), lesen), last_assistant_message=fertig)), "")
        self.assertEqual(self.hook(dict(self.zug(), last_assistant_message=fertig)), "")
        for bau in (("Write", {}), ("Edit", {}), ("Agent", {}), ("Bash", {"command": "python3 bau.py"}),
                    ("Bash", {"command": "echo x > a.txt"}), ("Bash", {"command": "find . -name a -delete"})):
            self.assertIn("block", self.hook(dict(self.zug(lesen, bau), last_assistant_message=fertig)), bau)
        self.assertIn("block", self.hook({"last_assistant_message": fertig}))   # ohne Protokoll wie bisher

    def test_systemzeilen_beginnen_keinen_neuen_zug(self):
        # Review 30.12.2026: Die Meldung eines Hintergrund-Agenten leerte die Werkzeugliste, der Bau davor zählte nicht mehr.
        fertig = "Das Werkzeug ist fertig gebaut und liegt im Ordner. " * 6
        for zeile in ({"message": {"role": "user", "content": "<task-notification>fertig</task-notification>"}},
                      {"origin": {"kind": "task-notification"}, "message": {"role": "user", "content": "fertig"}},
                      {"isCompactSummary": True, "message": {"role": "user", "content": "Zusammenfassung"}},
                      {"isMeta": True, "message": {"role": "user", "content": [{"type": "text", "text": "Skill"}]}}):
            eingabe = self.zug(("Write", {}))
            with open(eingabe["transcript_path"], "a", encoding="utf-8") as f:
                f.write("\n" + json.dumps(zeile))
            self.assertFalse(n.nur_beraten(eingabe), zeile)
            self.assertIn("block", self.hook(dict(eingabe, last_assistant_message=fertig)), zeile)

    def test_antwort_mit_so_geht_es_weiter_bleibt_ganz(self):
        text = "Die Entscheidung: fertig kaufen. " * 10 + "\n**So geht es weiter:** 1. Daten sichern."
        self.assertFalse(n.braucht_vorschlaege(text))

    def test_nur_lesende_befehle(self):
        for befehl in ("ls -la", "git status && git diff | head", "cat a.txt 2>/dev/null; wc -l b"):
            self.assertTrue(n.nur_lesen(befehl), befehl)
        for befehl in ("", "git commit -m x", "git push", "ls; rm a", "cat $(rm a)", "sed -i s/a/b/ x", "find . -exec rm {} +",
                       "ls & python3 bau.py", "cat <(rm a)", "git diff --output=a.txt"):
            self.assertFalse(n.nur_lesen(befehl), befehl)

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
