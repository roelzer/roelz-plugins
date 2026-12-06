"""Schwere Befunde blockieren den Abschluss (3.64): offener 🔴-Bericht des Reviewers sperrt Schranke und Merge.

Ohne KI: echte Git-Ordner, Berichte wie vom Agenten-Log-Hook (docs/pruefberichte/JJJJMMTT-HHMMSS-reviewer-<id>.md).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
from schranke import befunde  # noqa: E402
import deploy_sperre  # noqa: E402

ROT = "# Bericht reviewer – 2026-12-06 10:00\n\n🔴 Ein schwerer Befund\n\n## Kritisch\n- `1.000` wird als 1 gelesen.\n\n**Urteil:** 🔴 Nachbesserung nötig\n"
GRUEN = "# Bericht reviewer\n\nPlan-Treue ✅\n\n**Urteil:** 🟢 freigegeben\n"


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args], cwd=cwd,
                          check=True, capture_output=True, text=True).stdout.strip()


class Urteil(unittest.TestCase):
    def test_urteilszeile_zaehlt(self):
        self.assertEqual(befunde.urteil(ROT), "🔴")
        self.assertEqual(befunde.urteil(GRUEN), "🟢")

    def test_letzte_urteilszeile_gewinnt(self):
        self.assertEqual(befunde.urteil("🔴 erst\n\nVorheriges Urteil: 🔴\n**Urteil:** 🟡 kleine Punkte\n"), "🟡")

    def test_vorlage_mit_drei_zeichen_ist_kein_urteil(self):
        text = "Zusammenfassung\n\n5. **Urteil:** 🟢 freigegeben / 🟡 kleine Punkte / 🔴 Nachbesserung\n"
        self.assertIsNone(befunde.urteil(text))

    def test_ampel_am_anfang_und_wort(self):
        self.assertEqual(befunde.urteil("# Bericht reviewer – x\n\n🔴 Rechnet still falsch\n\nDetails …\n"), "🔴")
        self.assertEqual(befunde.urteil("Bericht\nUrteil: Rot – Nachbesserung\n"), "🔴")

    def test_rot_nur_im_text_ist_kein_urteil(self):
        text = "# Bericht reviewer\n\nPlan-Treue ✅\n\nFreigaben ohne Grund wären 🔴, hier keine.\n\n**Urteil:** 🟢\n"
        self.assertEqual(befunde.urteil(text), "🟢")


class Projekt(unittest.TestCase):
    def setUp(self):
        self.p = tempfile.mkdtemp(prefix="befunde-")
        self.schreibe(".claude/dev-team.json", json.dumps({"testbefehl": "true"}))
        self.schreibe(".gitignore", ".dev-team/\n")
        self.schreibe("src/rechner.py", "def lies(t):\n    return float(t)\n")
        git(self.p, "init", "-q", "-b", "main")
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", "start")
        git(self.p, "checkout", "-qb", "claude/werkzeug")
        self.schreibe("src/rechner.py", "def lies(t):\n    return float(t.replace(',', '.'))\n")
        git(self.p, "add", "-A")
        git(self.p, "commit", "-qm", "gebaut")
        self.n = 0

    def tearDown(self):
        shutil.rmtree(self.p, ignore_errors=True)

    def schreibe(self, rel, inhalt):
        pfad = os.path.join(self.p, rel)
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(inhalt)

    def bericht(self, text, versatz=5):
        self.n += 1
        zeit = (datetime.now() + timedelta(seconds=versatz + self.n)).strftime("%Y%m%d-%H%M%S")
        name = "%s-reviewer-a%d.md" % (zeit, self.n)
        self.schreibe("docs/pruefberichte/" + name, text)
        return name

    def commit(self, rel, inhalt, nachricht="fix"):
        self.schreibe(rel, inhalt)
        git(self.p, "add", rel)
        git(self.p, "commit", "-qm", nachricht)
        return git(self.p, "rev-parse", "--short", "HEAD")

    def offen(self):
        return befunde.offene_rote(self.p, self.p, befunde.seit_abzweig(self.p), "HEAD")


class OffeneRote(Projekt):
    def test_rot_ist_offen(self):
        name = self.bericht(ROT)
        offen = self.offen()
        self.assertEqual([n for n, _ in offen], [name])
        self.assertIn("keine Zeile", offen[0][1])

    def test_gruen_und_gelb_sperren_nicht(self):
        self.bericht(GRUEN)
        self.bericht("x\n**Urteil:** 🟡 kleine Punkte\n")
        self.assertEqual(self.offen(), [])

    def test_nachpruefung_mit_dateiname_hebt_auf(self):
        name = self.bericht(ROT)
        self.bericht("Nachprüfung von docs/pruefberichte/%s: BEHOBEN\n\n**Urteil:** 🟢\n" % name)
        self.assertEqual(self.offen(), [])

    def test_spaeteres_gruen_ohne_dateiname_reicht_nicht(self):
        name = self.bericht(ROT)
        self.bericht(GRUEN)
        self.assertEqual([n for n, _ in self.offen()], [name])

    def test_nachpruefung_weiter_rot_bleibt_offen(self):
        name = self.bericht(ROT)
        self.bericht("Nachprüfung %s: NICHT BEHOBEN\n**Urteil:** 🔴\n" % name)
        self.assertIn(name, [n for n, _ in self.offen()])

    def test_erledigt_mit_commit_und_test(self):
        name = self.bericht(ROT)
        sha = self.commit("tests/test_rechner.py", "def test_tausend():\n    assert True\n")
        self.schreibe("docs/BEFUNDE_ERLEDIGT.md", "- %s – %s – Test: tests/test_rechner.py – 1.000 = tausend\n" % (name, sha))
        self.assertEqual(self.offen(), [])

    def test_erledigt_ohne_testdatei_reicht_nicht(self):
        name = self.bericht(ROT)
        sha = self.commit("src/rechner.py", "def lies(t):\n    return 1000.0\n")
        self.schreibe("docs/BEFUNDE_ERLEDIGT.md", "- %s – %s – behoben\n" % (name, sha))
        offen = self.offen()
        self.assertEqual(len(offen), 1)
        self.assertIn("ändert keine Testdatei", offen[0][1])

    def test_erledigt_mit_altem_commit_reicht_nicht(self):
        alt = git(self.p, "rev-parse", "--short", "HEAD~1")
        name = self.bericht(ROT, versatz=600)
        self.schreibe("docs/BEFUNDE_ERLEDIGT.md", "- %s – %s – Test: x\n" % (name, alt))
        self.assertEqual(len(self.offen()), 1)

    def test_erledigt_commit_nicht_im_stand(self):
        name = self.bericht(ROT)
        git(self.p, "checkout", "-qb", "seitenzweig")
        sha = self.commit("tests/test_rechner.py", "def test_x():\n    assert True\n")
        git(self.p, "checkout", "-q", "claude/werkzeug")
        self.schreibe("docs/BEFUNDE_ERLEDIGT.md", "- %s – %s\n" % (name, sha))
        offen = self.offen()
        self.assertIn("nicht im geprüften Stand", offen[0][1])

    def test_simons_freigabe_hebt_auf(self):
        name = self.bericht(ROT)
        self.schreibe(".claude/freigaben.md", "| 2026-12-06 | befund | %s | Simon: „Das darf so bleiben.“ |\n" % name)
        self.assertEqual(self.offen(), [])
        self.schreibe(".claude/freigaben.md", "| 2026-12-06 | befund | %s | ich finde es harmlos |\n" % name)
        self.assertEqual(len(self.offen()), 1)

    def test_berichte_vor_dem_abzweig_zaehlen_nicht(self):
        alt = (datetime.now() - timedelta(days=2)).strftime("%Y%m%d-%H%M%S")
        self.schreibe("docs/pruefberichte/%s-reviewer-alt.md" % alt, ROT)
        self.assertEqual(self.offen(), [])

    def test_andere_rollen_zaehlen_nicht(self):
        zeit = (datetime.now() + timedelta(seconds=5)).strftime("%Y%m%d-%H%M%S")
        self.schreibe("docs/pruefberichte/%s-designer-a1.md" % zeit, ROT)
        self.assertEqual(self.offen(), [])


class MergeSperre(Projekt):
    def entscheide(self, befehl):
        return deploy_sperre.entscheiden({"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": self.p})

    def test_pr_merge_gesperrt_bei_offenem_rot(self):
        name = self.bericht(ROT)
        u = self.entscheide("gh api -X PUT repos/o/r/pulls/3/merge -f merge_method=merge")
        self.assertEqual(u[0], "deny", u)
        self.assertIn(name, u[1])
        self.assertIn("BEFUNDE_ERLEDIGT", u[1])

    def test_git_merge_auf_main_gesperrt(self):
        self.bericht(ROT)
        u = self.entscheide("git checkout main && git merge --no-ff claude/werkzeug -m fertig")
        self.assertEqual(u[0], "deny", u)

    def test_merge_in_arbeitszweig_frei(self):
        self.bericht(ROT)
        self.assertIsNone(self.entscheide("git merge main"))

    def test_nach_behebung_frei(self):
        name = self.bericht(ROT)
        sha = self.commit("tests/test_rechner.py", "def test_tausend():\n    assert True\n")
        self.schreibe("docs/BEFUNDE_ERLEDIGT.md", "- %s – %s – Test: tests/test_rechner.py\n" % (name, sha))
        self.assertIsNone(self.entscheide("gh pr merge 3 --merge"))

    def test_ohne_dev_team_kein_einwand(self):
        self.bericht(ROT)
        os.remove(os.path.join(self.p, ".claude", "dev-team.json"))
        self.assertIsNone(self.entscheide("gh pr merge 3 --merge"))


class Schranke(Projekt):
    def lauf(self):
        basis = git(self.p, "rev-parse", "main")
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "pruefe_tests.py"), "--basis", basis,
                            "--rolle", "projektleiter", "--ohne-lauf"], cwd=self.p, capture_output=True, text=True)
        return r.returncode, r.stdout

    def test_schranke_rot_bei_offenem_befund(self):
        name = self.bericht(ROT)
        code, aus = self.lauf()
        self.assertEqual(code, 1, aus)
        self.assertIn("Schwerer Befund offen", aus)
        self.assertIn(name, aus)

    def test_schranke_ohne_rot_ohne_meldung(self):
        self.bericht(GRUEN)
        code, aus = self.lauf()
        self.assertNotIn("Schwerer Befund offen", aus)


if __name__ == "__main__":
    unittest.main()
