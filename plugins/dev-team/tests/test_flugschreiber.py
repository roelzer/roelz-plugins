"""Tests für scripts/flugschreiber.py (Flugschreiber je Auftrag) und die Datenschutz-Vorlage – ohne KI, mit Beispieldaten."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKRIPT = os.path.join(PLUGIN, "scripts", "flugschreiber.py")
SPEC = importlib.util.spec_from_file_location("flugschreiber", SKRIPT)
fs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fs)


def schreibe(pfad, text):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(text)


class Flugschreiber(unittest.TestCase):
    def setUp(self):
        self.p = tempfile.mkdtemp()
        t0 = int(time.time()) - 3600
        kz = [
            {"ereignis": "start", "ts": t0, "agent": "reviewer"},
            {"ereignis": "ende", "ts": t0 + 300, "agent": "reviewer", "modell": "sonnet", "ampel": "🟡"},
            {"ereignis": "start", "ts": t0 + 400, "agent": "tester"},
            {"ereignis": "ende", "ts": t0 + 1000, "agent": "tester", "modell": "opus", "ampel": "🟢"},
            {"ereignis": "start", "ts": t0 + 1100, "agent": "reviewer"},
        ]
        schreibe(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"),
                 "\n".join(json.dumps(z, ensure_ascii=False) for z in kz) + "\nkaputt{\n")
        schreibe(os.path.join(self.p, "docs", "AGENTEN_LOG.md"),
                 "# Agenten-Protokoll\n\n| Zeit | | Agent | Auftrag / Ergebnis |\n|---|---|---|---|\n"
                 "| 2026-12-05 10:00 | ▶ | reviewer | Paket 1 prüfen |\n"
                 "| 2026-12-05 10:05 | ■ 🟡 | reviewer | 🟡 ein Befund ([Bericht](docs/pruefberichte/x.md)) |\n"
                 "| 2026-12-05 10:20 | ⛔ | designer | Budget verbraucht – nicht gestartet: Entwurf |\n")
        schreibe(os.path.join(self.p, "docs", "ENTSCHEIDUNGEN.md"),
                 "# Entscheidungen des Projektleiters\n\n`- Datum | was entschieden | warum | was es kostet`\n\n"
                 "## Auftrag: Beispiel\n"
                 "- 2026-12-05 | SQLite statt Postgres | eine Datei, kein Server | Umzug später ca. 1 Tag\n"
                 "2026-12-05 | Export-Format? | CSV (4:1) | Excel liest es direkt | gering | fachexperte: JSON\n"
                 "2026-12-05 | Rat statt Simon | Variante B | [A](design/a.html) | mittel\n")
        schreibe(os.path.join(self.p, ".claude", "freigaben.md"),
                 "# Freigaben\n# 2026-10-26 | beispiel | x | auskommentiert\n"
                 "2026-12-05 | neue-tabelle | tests/referenz/fall3.json | Simon im Chat 05.12.2026: „ja, nimm sie“\n")
        schreibe(os.path.join(self.p, "docs", "rat", "2026-12-05-beschluss.md"),
                 "# Rat: Export-Format\n\n**Empfehlung:** CSV (4:1, klar)\n")
        schreibe(os.path.join(self.p, "docs", "rat", "2026-12-05-fragen.md"), "# Fragen\n")
        schreibe(os.path.join(self.p, "docs", "TESTNACHWEIS.md"),
                 "# Testnachweis\n\n| Zeit | Stand | Rolle | Ergebnis | bestanden | Fehler | Freigabe |\n"
                 "|---|---|---|---|---|---|---|\n"
                 "| 2026-12-05 10:30 | abc1234 | entwickler | 🔴 | 10 | 2 | – |\n"
                 "| 2026-12-05 11:00 | def5678 | projektleiter | 🟢 | 12 | 0 | – |\n")
        g = ["git", "-C", self.p, "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(["git", "init", "-q", self.p], check=True)
        subprocess.run(g + ["commit", "-q", "--allow-empty", "-m", "Paket 1: Import mit Tests"], check=True)

    def tearDown(self):
        shutil.rmtree(self.p, ignore_errors=True)

    def erzeugen(self, *args):
        rc = fs.main(["--projekt", self.p] + list(args))
        self.assertEqual(rc, 0)
        return open(os.path.join(self.p, "docs", "FLUGSCHREIBER.md"), encoding="utf-8").read()

    def test_verbrauch_aus_kennzahlen(self):
        t = self.erzeugen()
        self.assertIn("3 gestartet, 2 beendet", t)
        self.assertIn("1 vom Kostenwächter gesperrt", t)
        self.assertIn("Agentenzeit:** 15 min", t)            # 300 s + 600 s
        self.assertIn("| reviewer | 2 | 5 min | sonnet | 🟡 |", t)
        self.assertIn("| tester | 1 | 10 min | opus | 🟢 |", t)
        self.assertIn("Kosten:** nicht erfasst", t)

    def test_kosten_angegeben_oder_erfasst(self):
        self.assertIn("Kosten:** 11 $", self.erzeugen("--kosten", "11 $"))
        with open(os.path.join(self.p, ".dev-team", "kennzahlen.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps({"ereignis": "ende", "ts": int(time.time()), "agent": "reviewer", "kosten_usd": 1.5}) + "\n")
        self.assertIn("Kosten:** 1.50 $", self.erzeugen())

    def test_entscheidungen_mit_wer_und_warum(self):
        t = self.erzeugen()
        self.assertIn("| 2026-12-05 | Projektleiter | SQLite statt Postgres | eine Datei, kein Server | Umzug später ca. 1 Tag |", t)
        self.assertIn("| Rat | Export-Format? → CSV (4:1) | Excel liest es direkt (Gegenstimme: fachexperte: JSON) | gering |", t)
        self.assertIn("| Rat (statt Simon) | Variante B |", t)
        self.assertIn("| Simon (Freigabe) | Freigabe „neue-tabelle“ für tests/referenz/fall3.json |", t)
        self.assertNotIn("auskommentiert", t)
        self.assertNotIn("was entschieden", t)               # Formatzeile der Vorlage zählt nicht

    def test_zeitleiste_rat_schranke_commits(self):
        t = self.erzeugen()
        self.assertIn("Rat: Export-Format – Empfehlung:** CSV (4:1, klar) ([Protokoll](rat/2026-12-05-beschluss.md))", t)
        self.assertNotIn("2026-12-05-fragen.md", t)
        self.assertIn("| 2026-12-05 11:00 | Schranke | 🟢 Rolle projektleiter, Stand def5678: 12 Tests bestanden, 0 Fehler |", t)
        self.assertIn("Test-Schranke:** 2 Läufe, 1 grün, 1 rot", t)
        self.assertIn("Paket 1: Import mit Tests", t)
        self.assertIn("⛔ gesperrt designer", t)
        zeiten = [z.split(" | ")[0] for z in t.split("## Zeitleiste")[1].splitlines() if z.startswith("| 20")]
        self.assertEqual(zeiten, sorted(zeiten))             # zeitlich geordnet

    def test_seit_filtert(self):
        t = self.erzeugen("--seit", "2026-12-06")
        self.assertIn("Keine Entscheidungen festgehalten.", t)
        self.assertNotIn("Paket 1 prüfen", t)

    def test_leeres_projekt_stuerzt_nicht(self):
        leer = tempfile.mkdtemp()
        try:
            self.assertEqual(fs.main(["--projekt", leer, "--ausgabe", os.path.join(leer, "f.md")]), 0)
            t = open(os.path.join(leer, "f.md"), encoding="utf-8").read()
            self.assertIn("Keine Agentenläufe erfasst.", t)
            self.assertIn("Keine Ereignisse gefunden.", t)
        finally:
            shutil.rmtree(leer, ignore_errors=True)

    def test_aufruf_als_skript(self):
        r = subprocess.run([sys.executable, SKRIPT, "--projekt", self.p, "--ausgabe", "-"],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("# Flugschreiber"))


class Einbindung(unittest.TestCase):
    def lies(self, *teile):
        return open(os.path.join(PLUGIN, *teile), encoding="utf-8").read()

    def test_datenschutz_vorlage(self):
        v = self.lies("vorlagen", "datenschutz.md")
        self.assertIn("Keine Rechtsberatung", v)
        self.assertIn("prüfen", v)
        for wort in ("Zweck", "Datenarten", "Betroffene", "Empfänger", "Löschfrist", "Technische"):
            self.assertIn(wort, v)
        for wort in ("Auskunft", "Berichtigung", "Löschen", "Export", "Löschfristen umgesetzt"):
            self.assertIn(wort, v)

    def test_verweise(self):
        self.assertIn("vorlagen/datenschutz.md", self.lies("wissen", "grundgesetz", "team.md"))
        self.assertIn("flugschreiber.py", self.lies("skills", "auftrag", "abschnitte", "pruefen-bericht.md"))
        u = self.lies("skills", "uebergabe", "SKILL.md")
        self.assertIn("docs/DATENSCHUTZ.md", u)
        self.assertIn("flugschreiber.py", u)


if __name__ == "__main__":
    unittest.main()
