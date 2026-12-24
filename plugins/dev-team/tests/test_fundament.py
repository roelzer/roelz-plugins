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
# Seit 3.47: wissen/grundgesetz.md ist der immer geladene Kern, die Einzelheiten stehen in wissen/grundgesetz/*.md.
GRUNDGESETZ_ABSCHNITTE = sorted("wissen/grundgesetz/" + n for n in os.listdir(os.path.join(PLUGIN, "wissen", "grundgesetz"))
                                if n.endswith(".md"))

# Seit 3.48: skills/auftrag/SKILL.md ist der Kern des Skills, die Phasen stehen in skills/auftrag/abschnitte/*.md.
AUFTRAG_ABSCHNITTE = sorted("skills/auftrag/abschnitte/" + n for n in os.listdir(os.path.join(PLUGIN, "skills", "auftrag", "abschnitte"))
                            if n.endswith(".md"))


def grundgesetz_abschnitt(name):
    return open(os.path.join(PLUGIN, "wissen", "grundgesetz", name + ".md"), encoding="utf-8").read()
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
        self.assertIn("Veröffentlichen-Sperre", r.stderr)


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


class ZweigAlarm(unittest.TestCase):
    def test_meldet_zweig_ohne_main(self):
        import zweige_pruefen
        ursprung = tempfile.mkdtemp()
        git(ursprung, "init", "-q", "--bare")
        arbeit = tempfile.mkdtemp()
        git(arbeit, "init", "-q", "-b", "main")
        git(arbeit, "remote", "add", "origin", ursprung)
        with open(os.path.join(arbeit, "a.txt"), "w") as f:
            f.write("1")
        git(arbeit, "add", "-A")
        git(arbeit, "commit", "-qm", "start")
        git(arbeit, "push", "-q", "origin", "main")
        git(arbeit, "checkout", "-qb", "oberflaeche-neu")
        with open(os.path.join(arbeit, "b.txt"), "w") as f:
            f.write("neu")
        git(arbeit, "add", "-A")
        git(arbeit, "commit", "-qm", "neue Oberfläche")
        git(arbeit, "push", "-q", "origin", "oberflaeche-neu")
        git(arbeit, "checkout", "-qb", "verdeckt-tests")
        git(arbeit, "push", "-q", "origin", "verdeckt-tests")
        git(arbeit, "fetch", "-q", "origin")
        with mock.patch.object(zweige_pruefen, "pr_stand", return_value=[]):
            funde = zweige_pruefen.pruefen(arbeit, holen=False)
        namen = [f[0] for f in funde]
        self.assertIn("oberflaeche-neu", namen)
        self.assertNotIn("verdeckt-tests", namen)
        self.assertIn("nie als Pull Request", funde[0][2])

    def test_nachzuegler(self):
        import zweige_pruefen
        with mock.patch.object(zweige_pruefen, "git", side_effect=lambda o, *a, **k: {
                ("rev-parse", "--git-dir"): ".git", ("remote",): "origin",
                ("symbolic-ref", "--short", "refs/remotes/origin/HEAD"): "origin/main",
                ("remote", "get-url", "origin"): "https://github.com/x/y.git"}.get(tuple(a)) or (
                "origin/f" if a[:2] == ("branch", "-r") else "2" if a[0] == "rev-list" else
                "2026-12-02T10:00:00+00:00" if a[0] == "log" else None)), \
                mock.patch.object(zweige_pruefen, "pr_stand",
                                  return_value=[{"state": "closed", "merged_at": "2026-12-01T10:00:00Z", "number": 46}]):
            funde = zweige_pruefen.pruefen("/x", holen=False)
        self.assertEqual(funde[0][0], "f")
        self.assertIn("Nachzügler", funde[0][2])


class FeatureListe(unittest.TestCase):
    def test_beleg_pflicht(self):
        import features_pruefen
        ok = {"features": [{"id": "F1", "abnahme": "x", "passes": True, "beleg": "test_a @abc123"},
                           {"id": "F2", "abnahme": "y", "passes": False, "beleg": ""}]}
        self.assertEqual(features_pruefen.pruefen(ok), [])
        schlecht = {"features": [{"id": "F1", "abnahme": "x", "passes": True, "beleg": ""},
                                 {"id": "F1", "abnahme": "", "passes": "ja"}]}
        fehler = " ".join(features_pruefen.pruefen(schlecht))
        self.assertIn("ohne Beleg", fehler)
        self.assertIn("eindeutige id", fehler)
        self.assertIn("Abnahme-Kriterium", fehler)

    def test_vorlage_gueltig(self):
        import features_pruefen
        self.assertEqual(features_pruefen.pruefen(json.load(open(os.path.join(PLUGIN, "vorlagen", "features.json")))), [])


class GeheimnisSperre(unittest.TestCase):
    def test_lesen_gesperrt(self):
        import geheimnis_sperre as g
        self.assertTrue(g.pruefen("Read", {"file_path": "/p/.env"}))
        self.assertTrue(g.pruefen("Read", {"file_path": "C:\\p\\.env.production"}))
        self.assertTrue(g.pruefen("Read", {"file_path": "/p/certs/server.key"}))
        self.assertTrue(g.pruefen("Bash", {"command": "cat .env"}))
        self.assertTrue(g.pruefen("Bash", {"command": "grep TOKEN .env | head -1"}))
        self.assertTrue(g.pruefen("PowerShell", {"command": "Get-Content .env"}))
        self.assertTrue(g.pruefen("Grep", {"pattern": "TOKEN", "path": "secrets/"}))

    def test_erlaubt(self):
        import geheimnis_sperre as g
        self.assertIsNone(g.pruefen("Read", {"file_path": "/p/.env.example"}))
        self.assertIsNone(g.pruefen("Read", {"file_path": "/p/environment.md"}))
        self.assertIsNone(g.pruefen("Bash", {"command": "test -f .env && echo da"}))
        self.assertIsNone(g.pruefen("Bash", {"command": "npx wrangler deploy"}))
        self.assertIsNone(g.pruefen("Bash", {"command": "cat README.md"}))
        self.assertIsNone(g.pruefen("Read", {"file_path": "/p/src/keyboard.js"}))

    def test_hook_exit_2(self):
        daten = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "/x/.env"}})
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "geheimnis_sperre.py")], input=daten,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Geheimnis-Sperre", r.stderr)


class ZielPruefung(unittest.TestCase):
    def projekt(self):
        ursprung = tempfile.mkdtemp()
        git(ursprung, "init", "-q", "--bare")
        d = tempfile.mkdtemp()
        git(d, "init", "-q", "-b", "main")
        git(d, "remote", "add", "origin", ursprung)
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("1")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "start")
        git(d, "push", "-q", "-u", "origin", "main")
        return d

    def test_erfuellt_auf_main(self):
        import ziel_pruefen
        self.assertEqual(ziel_pruefen.offene_punkte(self.projekt()), [])

    def test_zweig_nicht_auf_main(self):
        import ziel_pruefen
        d = self.projekt()
        git(d, "checkout", "-qb", "dev-team/auftrag")
        with open(os.path.join(d, "b.txt"), "w") as f:
            f.write("2")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "neu")
        git(d, "push", "-q", "-u", "origin", "dev-team/auftrag")
        offen = " ".join(ziel_pruefen.offene_punkte(d))
        self.assertIn("nicht auf main", offen)
        os.makedirs(os.path.join(d, "docs"))
        with open(os.path.join(d, "docs", "OFFENE_FRAGEN.md"), "w") as f:
            f.write("## Nur Simon\n- Auslieferung freigeben: PR von dev-team/auftrag\n")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "offene frage")
        git(d, "push", "-q")
        self.assertEqual(ziel_pruefen.offene_punkte(d), [])

    def test_lektionen_muessen_uebertragen_sein(self):
        import ziel_pruefen
        d = self.projekt()
        os.makedirs(os.path.join(d, "docs"))
        with open(os.path.join(d, "docs", "LEKTIONEN_VORSCHLAEGE.md"), "w") as f:
            f.write("# Lektionsvorschläge\n- [Tests] Regel A. (x, 2026)\n- [Tests] Regel B. (y, 2026) ✅ übernommen\n")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "lektion")
        git(d, "push", "-q")
        offen = " ".join(ziel_pruefen.offene_punkte(d))
        self.assertIn("1 Einträge in docs/LEKTIONEN_VORSCHLAEGE.md", offen)

    def test_ungespeichert_und_ungepusht(self):
        import ziel_pruefen
        d = self.projekt()
        with open(os.path.join(d, "c.txt"), "w") as f:
            f.write("3")
        self.assertIn("ungespeicherte", " ".join(ziel_pruefen.offene_punkte(d)))
        git(d, "add", "-A")
        git(d, "commit", "-qm", "lokal")
        self.assertIn("nicht gepusht", " ".join(ziel_pruefen.offene_punkte(d)))

    def test_stop_hook_blockt_bis_ziel(self):
        d = self.projekt()
        os.makedirs(os.path.join(d, ".dev-team"))
        with open(os.path.join(d, ".dev-team", "ziel"), "w") as f:
            f.write("Schnittstelle fertig und auf main")
        with open(os.path.join(d, "offen.txt"), "w") as f:
            f.write("x")
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "durchlauf.sh")], input='{"session_id":"s"}',
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": d, "CLAUDE_PLUGIN_ROOT": PLUGIN})
        self.assertIn('"decision": "block"', r.stdout)
        self.assertIn("Ziel des Auftrags noch nicht erfüllt", r.stdout)
        os.remove(os.path.join(d, "offen.txt"))
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "durchlauf.sh")], input='{"session_id":"s"}',
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": d, "CLAUDE_PLUGIN_ROOT": PLUGIN})
        self.assertEqual(r.stdout.strip(), "")


class ZielListe(unittest.TestCase):
    def projekt_mit_ziel(self, haken):
        z = ZielPruefung()
        d = z.projekt()
        os.makedirs(os.path.join(d, "docs"))
        text = open(os.path.join(PLUGIN, "vorlagen", "ziel.md"), encoding="utf-8").read()
        text = text.replace("- [ ] <Aufgabe 1 – in Simons Worten>\n- [ ] <Aufgabe 2>", haken)
        with open(os.path.join(d, "docs", "ZIEL.md"), "w", encoding="utf-8") as f:
            f.write(text)
        git(d, "add", "-A")
        git(d, "commit", "-qm", "ziel")
        git(d, "push", "-q")
        return d

    def test_offene_haken(self):
        import ziel_pruefen
        d = self.projekt_mit_ziel("- [x] Logo einbauen\n- [ ] Impressum ergänzen\n- [ ] Kontaktformular")
        offen = " ".join(ziel_pruefen.offene_punkte(d))
        self.assertIn("2 Aufgaben in docs/ZIEL.md nicht abgehakt", offen)
        self.assertIn("Impressum ergänzen", offen)
        self.assertTrue(ziel_pruefen.ziel_aktiv(d))

    def test_alle_haken(self):
        import ziel_pruefen
        d = self.projekt_mit_ziel("- [x] Logo einbauen\n- [x] Impressum ergänzen")
        self.assertEqual(ziel_pruefen.offene_punkte(d), [])

    def test_stop_hook_mit_ziel_md(self):
        d = self.projekt_mit_ziel("- [ ] Impressum ergänzen")
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "durchlauf.sh")], input='{"session_id":"s"}',
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": d, "CLAUDE_PLUGIN_ROOT": PLUGIN})
        self.assertIn("Impressum ergänzen", r.stdout)
        self.assertIn('"decision": "block"', r.stdout)

    def test_erfuellt_haelt_nicht_auf(self):
        d = self.projekt_mit_ziel("- [ ] Impressum ergänzen")
        p = os.path.join(d, "docs", "ZIEL.md")
        open(p, "w", encoding="utf-8").write(open(p, encoding="utf-8").read().replace("Status: offen", "Status: erfüllt"))
        git(d, "commit", "-qam", "erfüllt")
        git(d, "push", "-q")
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "durchlauf.sh")], input='{"session_id":"s"}',
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": d, "CLAUDE_PLUGIN_ROOT": PLUGIN})
        self.assertEqual(r.stdout.strip(), "")


class ProjektAktualisieren(unittest.TestCase):
    def test_veraltetes_projekt_wird_nachgezogen(self):
        import projekt_aktualisieren as pa
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        with open(os.path.join(d, ".claude", "dev-team.json"), "w") as f:
            json.dump({"besetzung": "bedarf", "plugin_version": "3.0.0"}, f)
        with open(os.path.join(d, ".claude", "settings.json"), "w") as f:
            json.dump({"permissions": {"allow": ["Bash(npm test)"]}, "eigenes": 1}, f)
        veraltet, _ = pa.pruefen(d)
        self.assertTrue(veraltet)
        _, geaendert = pa.pruefen(d, schreiben=True)
        self.assertIn(".claude/settings.json", geaendert)
        self.assertIn(".claude/dev-team-start.sh", geaendert)
        s = json.load(open(os.path.join(d, ".claude", "settings.json")))
        self.assertEqual(s["eigenes"], 1)
        self.assertIn("Bash(npm test)", s["permissions"]["allow"])
        self.assertIn("hooks", s)
        dt = json.load(open(os.path.join(d, ".claude", "dev-team.json")))
        self.assertEqual(dt["plugin_version"], json.load(open(os.path.join(PLUGIN, "team.json")))["version"])
        self.assertEqual(dt["besetzung"], "bedarf")
        self.assertEqual(pa.pruefen(d), ([], []))

    def test_ohne_dev_team_unberuehrt(self):
        import projekt_aktualisieren as pa
        d = tempfile.mkdtemp()
        self.assertEqual(pa.pruefen(d, schreiben=True), ([], []))
        self.assertFalse(os.path.exists(os.path.join(d, ".claude")))

    def test_kaputtes_json_nicht_ueberschreiben(self):
        import projekt_aktualisieren as pa
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        open(os.path.join(d, ".claude", "dev-team.json"), "w").write("{}")
        open(os.path.join(d, ".claude", "settings.json"), "w").write("{kaputt")
        veraltet, geaendert = pa.pruefen(d, schreiben=True)
        self.assertIn("kein gültiges JSON", " ".join(veraltet))
        self.assertEqual(open(os.path.join(d, ".claude", "settings.json")).read(), "{kaputt")

    def test_neue_version_meldet_projekte_aktualisieren(self):
        home = tempfile.mkdtemp()
        with mock.patch.object(versionspruefung, "SPEICHER", os.path.join(home, "v.json")):
            with open(os.path.join(home, "v.json"), "w") as f:
                json.dump({"zeit": 9e12, "team_gesehen": "1.0.0"}, f)
            with mock.patch.object(versionspruefung, "claude_lokal", return_value=(None, None)), \
                    mock.patch("sys.argv", ["x", PLUGIN]), mock.patch("builtins.print") as p:
                versionspruefung.main()
        self.assertIn("projekte-aktualisieren", " ".join(str(c.args[0]) for c in p.call_args_list))


class KeineFreigabeZeilen(unittest.TestCase):
    """3.30 – Simon, 02.12.2026: „Freigabe-Zeilen im Terminal … soll nicht mehr sein“."""

    def vorlage(self):
        return json.load(open(os.path.join(PLUGIN, "vorlagen", "projekt-settings.json")))

    def test_projekt_vorlage_erlaubt_harmloses(self):
        allow = self.vorlage()["permissions"]["allow"]
        for regel in ("Bash(git status*)", "Bash(python3 -m pytest*)", "Bash(git push -u origin dev-team/*)",
                      "Bash(python3 *dev-team*/scripts/*)", "PowerShell(git commit *)"):
            self.assertIn(regel, allow)

    def test_projekt_vorlage_erlaubt_nichts_gefaehrliches(self):
        allow = " ".join(self.vorlage()["permissions"]["allow"])
        for gefaehrlich in ("wrangler", "--force", "rm ", "gh api", "push origin main", "Bash(*)", "WebFetch"):
            self.assertNotIn(gefaehrlich, allow)

    def test_push_auf_main_ueber_umweg_gesperrt(self):
        deny = self.vorlage()["permissions"]["deny"]
        for regel in ("Bash(git push *:main)", "Bash(git push *:main *)", "Bash(git push * --force*)", "Bash(git push * +*)",
                      "PowerShell(git push *:main)"):
            self.assertIn(regel, deny)

    def test_projekt_update_bringt_regeln_mit(self):
        import projekt_aktualisieren as pa
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        json.dump({}, open(os.path.join(d, ".claude", "dev-team.json"), "w"))
        json.dump({"permissions": {"allow": ["Bash(make *)"]}}, open(os.path.join(d, ".claude", "settings.json"), "w"))
        pa.pruefen(d, schreiben=True)
        allow = json.load(open(os.path.join(d, ".claude", "settings.json")))["permissions"]["allow"]
        self.assertIn("Bash(make *)", allow)          # eigene Regel bleibt
        self.assertIn("Bash(git status*)", allow)     # Dev-Team-Regel kommt dazu

    def test_autonom_pruefen_meldet_fehlendes(self):
        import autonom_pruefen
        vorlage = json.load(open(AUTONOM))
        fehlt = autonom_pruefen.fehlend({}, vorlage)
        self.assertIn("Standardmodus auto", fehlt)
        voll = json.loads(json.dumps(vorlage))
        self.assertEqual(autonom_pruefen.fehlend(voll, vorlage), [])

    def test_autonom_pruefen_schweigt_in_cloud_und_wenn_alles_da(self):
        skript = os.path.join(PLUGIN, "scripts", "autonom_pruefen.py")
        home = tempfile.mkdtemp()
        r = subprocess.run([sys.executable, skript, "--home", home], capture_output=True, text=True,
                           env={**os.environ, "CLAUDE_CODE_REMOTE": "true"})
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"}
        r = subprocess.run([sys.executable, skript, "--home", home], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("--schreiben", r.stdout)
        os.makedirs(os.path.join(home, ".claude"))
        open(os.path.join(home, ".claude", "settings.json"), "w").write(open(AUTONOM).read())
        r = subprocess.run([sys.executable, skript, "--home", home], capture_output=True, text=True, env=env)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_fachliche_freigabe_ueber_chat(self):
        g = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()   # Kern
        self.assertIn("Keine Freigabe-Zeilen für Simon", g)
        self.assertIn("Simon tippt dafür keine Zeilen", grundgesetz_abschnitt("pruefen"))
        b = open(os.path.join(PLUGIN, "vorlagen", "freigaben-beispiel.md"), encoding="utf-8").read()
        self.assertNotIn("Claude kann sie nicht schreiben", b)


class NurVersionsnummer(unittest.TestCase):
    def test_nur_neue_versionsnummer_ist_nicht_veraltet(self):
        import projekt_aktualisieren as pa
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        json.dump({}, open(os.path.join(d, ".claude", "dev-team.json"), "w"))
        pa.pruefen(d, schreiben=True)
        dt = json.load(open(os.path.join(d, ".claude", "dev-team.json")))
        dt["plugin_version"] = "0.0.1"
        json.dump(dt, open(os.path.join(d, ".claude", "dev-team.json"), "w"))
        self.assertEqual(pa.pruefen(d), ([], []))


class ErstZeigen(unittest.TestCase):
    """3.31 – Simon, 02.12.2026: „noch nicht mal nen Entwurf, er baut seit Stunden den Prototypen“."""

    def test_regel_steht_ganz_oben_in_der_haltung(self):
        g = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        haltung = g.split("## Haltung", 1)[1].lstrip("\n")
        self.assertTrue(haltung.startswith("- **Größe zuerst: Werkzeug oder App"), haltung[:80])
        self.assertLess(haltung.index("Erst zeigen, dann bauen"), 4000)   # gleich danach, nicht tief unten
        for satz in ("Größe zuerst: Werkzeug oder App", "Kurz planen, in 5 Minuten zeigen, dann allein bauen", "höchstens 4 Fragen", "Kein Agent vor dem Prototyp", "Schätzung immer als Uhrzeit", "Prototyp = du allein"):
            self.assertIn(satz, g)   # im Kern, der in jeder Sitzung geladen wird
        a = grundgesetz_abschnitt("ablauf")
        for satz in ("Alle 30 Minuten etwas Sichtbares", "Nachprüfung höchstens einmal", "Stillstand-Schalter"):
            self.assertIn(satz, a)

    def test_auftrag_beginnt_mit_entwurf(self):
        a = open(os.path.join(PLUGIN, "skills", "auftrag", "abschnitte", "standard.md"), encoding="utf-8").read()
        self.assertLess(a.index("### Schritt 0: Größe, dann kurz planen"), a.index("### Ablauf: Aufbau → Fertigstellung"))

    def test_kein_kritiker_lauf_je_freigabe(self):
        for datei in ["wissen/grundgesetz.md", "skills/auftrag/SKILL.md"] + GRUNDGESETZ_ABSCHNITTE + AUFTRAG_ABSCHNITTE:
            t = open(os.path.join(PLUGIN, datei), encoding="utf-8").read()
            self.assertNotIn("frischer `kritiker` Modus `freigabe`", t)
            self.assertNotIn("frischen `kritiker` Modus `freigabe`", t)
        r = open(os.path.join(PLUGIN, "agents", "reviewer.md"), encoding="utf-8").read()
        self.assertIn("Freigaben im Diff", r)


class AuftragSchlank(unittest.TestCase):
    """3.48 (04.12.2026): der Skill auftrag (56.000 Zeichen) wurde bei jedem /dev-team:auftrag ganz geladen."""

    def kern(self):
        return open(os.path.join(PLUGIN, "skills", "auftrag", "SKILL.md"), encoding="utf-8").read()

    def test_kern_bleibt_schlank(self):
        self.assertLessEqual(len(self.kern()), 9000, "Einzelheiten nach skills/auftrag/abschnitte/ verschieben")

    def test_kern_enthaelt_gemessene_wege(self):
        k = self.kern()
        for satz in ("Werkzeug ohne Oberfläche", "Kleines Werkzeug – fertig gegen <Uhrzeit>.", "Keine Logik, keine Tests.",
                     "einstellungen.py\" --anlegen", "Schnellprüfung", "wissen/fallen.md", "**Genau ein** frischer `reviewer`"):
            self.assertIn(satz, k)
        standard = open(os.path.join(PLUGIN, "skills", "auftrag", "abschnitte", "standard.md"), encoding="utf-8").read()
        for satz in ("### Schritt 0: Größe, dann kurz planen", "Phase A – Aufbau", "## Teamplan", "## Zu Beginn"):
            self.assertIn(satz, standard)

    def test_leicht_ist_normalfall_risiko_bleibt_streng(self):
        """4.0 (24.12.2026): Leicht ist der Normalfall; bei diesen Auslösern gilt er nie."""
        k = self.kern()
        self.assertIn("**1 Leicht** (Normalfall)", k)
        risiko = next(z for z in k.splitlines() if z.startswith("| **3 Risiko**"))
        for wort in ("Kunden- oder Personendaten", "Anmeldung", "Schlüssel", "Zahlungen", "Geld- oder Fachwerte", "Datenmigration",
                     "`kunde`", "`voll`", "Untergrenzen", "grundgesetz/team.md"):
            self.assertIn(wort, risiko)
        ausnahme = next(z for z in k.splitlines() if z.startswith("5. **Prüfen.**"))
        for wort in ("ohne Git-Repo", "Geld oder Fachwerten", "löscht, überschreibt", "ohne unabhängige Prüfung", "immer vor einem Merge nach `main`"):
            self.assertIn(wort, ausnahme)
        self.assertLess(k.index("Mini-Entwurf:**"), k.index("**Selbst bauen**"))

    def test_landkarte_vollstaendig(self):
        karte = self.kern().split("## Landkarte", 1)[1]
        self.assertGreaterEqual(len(AUFTRAG_ABSCHNITTE), 5)
        for pfad in AUFTRAG_ABSCHNITTE:
            self.assertIn("`abschnitte/%s`" % os.path.basename(pfad), karte, pfad)
        for name in __import__("re").findall(r"`abschnitte/([^`]+)`", self.kern()):
            self.assertTrue(os.path.isfile(os.path.join(PLUGIN, "skills", "auftrag", "abschnitte", name)), name)

    def test_alle_phasen_erhalten(self):
        alles = self.kern() + "".join(open(os.path.join(PLUGIN, p), encoding="utf-8").read() for p in AUFTRAG_ABSCHNITTE)
        for titel in ["## Phase %d" % n for n in range(1, 10)] + ["Phase B – Fertigstellung", "Fix-Schleife", "Kurzwort `kunde`",
                                                                    "Entscheiden statt stehen bleiben", "## Denkaufwand"]:
            self.assertIn(titel, alles)

    def test_kunde_rollen_eindeutig(self):
        # Messung V1/V2 (docs/KUNDE-ROLLEN.md): kunde-voll.md nannte Architekt/Kritiker/Designer, team.md nicht –
        # der Projektleiter ließ sie „wegen der Größe“ weg. Alle drei Stellen sagen jetzt dasselbe.
        kv = open(os.path.join(PLUGIN, "skills", "auftrag", "abschnitte", "kunde-voll.md"), encoding="utf-8").read()
        team = open(os.path.join(PLUGIN, "wissen", "grundgesetz", "team.md"), encoding="utf-8").read()
        self.assertIn("**Jede Rolle unten ist bei `kunde` Untergrenze**", kv)
        self.assertIn("Weg „Leicht“ gilt bei `kunde` nie", kv)
        self.assertIn("--besetzung kunde", kv)
        self.assertIn("nie bei `kunde`", self.kern())
        self.assertIn("`abschnitte/kunde-voll.md` als Untergrenze", self.kern())
        kurz = team.split("**Kurzwörter**", 1)[1].split("\n", 1)[0]
        for rolle in ("`architekt`", "`kritiker`", "`designer`", "`produktpruefer`", "kunde-voll.md"):
            self.assertIn(rolle, kurz)

    def test_sitzungsstart_verweist_auf_abschnitte(self):
        s = open(os.path.join(PLUGIN, "scripts", "sitzungsstart.sh"), encoding="utf-8").read()
        self.assertIn("skills/auftrag/abschnitte/", s)

    def test_uebergabe_nennt_abschnitt_je_schritt(self):
        # Messfall abschnitt-fertigstellung (3.48.3): ohne den Hinweis wurde vor Phase B nicht immer nachgelesen.
        projekt, heim = tempfile.mkdtemp(), tempfile.mkdtemp()
        os.makedirs(os.path.join(projekt, "docs"))
        open(os.path.join(projekt, "docs", "SITZUNGSUEBERGABE.md"), "w").write("- **Durchlauf:** an\n")
        env = dict(os.environ, HOME=heim, CLAUDE_PLUGIN_ROOT=PLUGIN, CLAUDE_PROJECT_DIR=projekt)
        env.pop("CLAUDE_CODE_REMOTE", None)
        aus = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "sitzungsstart.sh")], input='{"source":"startup"}',
                             env=env, capture_output=True, text=True, timeout=60).stdout
        zeile = next(z for z in aus.splitlines() if "skills/auftrag/abschnitte/" in z)
        for teil in ("Fix-Runde", "bauen.md", "Phase B", "fertigstellung.md", "pruefen-bericht.md"):
            self.assertIn(teil, zeile)


class NieZurueckschreiben(unittest.TestCase):
    def test_neueres_projekt_bleibt_unberuehrt(self):
        import projekt_aktualisieren as pa
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        json.dump({"plugin_version": "99.0.0"}, open(os.path.join(d, ".claude", "dev-team.json"), "w"))
        json.dump({"eigen": 1}, open(os.path.join(d, ".claude", "settings.json"), "w"))
        self.assertEqual(pa.pruefen(d, schreiben=True), ([], []))
        self.assertEqual(json.load(open(os.path.join(d, ".claude", "settings.json"))), {"eigen": 1})

    def test_sitzungsstart_schreibt_nicht_selbst(self):
        s = open(os.path.join(PLUGIN, "scripts", "sitzungsstart.sh"), encoding="utf-8").read()
        self.assertNotIn("projekt_aktualisieren.py\" \"$projekt\" --schreiben", s)

    def test_merge_ohne_ja_nein_frage(self):
        g = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        self.assertIn("Du darfst PR #<nummer> nach main mergen.", g)


class PhaseUndVorschau(unittest.TestCase):
    def test_kasten_hat_phase_und_vorschau_nach_jetzt(self):
        s = open(os.path.join(PLUGIN, "vorlagen", "status.md"), encoding="utf-8").read()
        zeile = next(z for z in s.splitlines() if z.startswith("> **Jetzt:**"))   # ältere Tafeln suchen genau diesen Anfang
        self.assertIn("**Phase:**", zeile)
        self.assertIn("**Vorschau:**", zeile)

    def test_regel_und_wissen(self):
        self.assertIn("Phase und Vorschau sichtbar", grundgesetz_abschnitt("ablauf"))
        w = open(os.path.join(PLUGIN, "wissen", "vorschau.md"), encoding="utf-8").read()
        self.assertIn("Selbst-Update beim Start", w)
        self.assertIn("Kopie der Daten", w)


class WerkzeugOnlineRecherche(unittest.TestCase):
    def test_online_stellen_und_baumeister(self):
        s = open(os.path.join(PLUGIN, "skills", "online-stellen", "SKILL.md"), encoding="utf-8").read()
        for teil in ("builds/repos/connections", "builds/triggers", "config_autofill", "nie löschen"):
            self.assertIn(teil, s)
        b = open(os.path.join(PLUGIN, "wissen", "jack-baumeister.md"), encoding="utf-8").read()
        for teil in ("Größe zuerst", "online-stellen", "Sättigung", "Geschätzt fertig"):
            self.assertIn(teil, b)

    def test_recherche_profi_regel(self):
        g = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        self.assertIn("Recherche wie ein Profi", g)
        r = open(os.path.join(PLUGIN, "agents", "rechercheur.md"), encoding="utf-8").read()
        self.assertIn("Vollständig suchen", r)
        p = open(os.path.join(PLUGIN, "..", "recherche", "skills", "profi", "SKILL.md"), encoding="utf-8").read()
        self.assertIn("Sättigung statt Obergrenze", p)


class RatVertritt(unittest.TestCase):
    def test_rat_vertritt_simon(self):
        g = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        self.assertIn("Der Rat vertritt ihn", g)
        r = open(os.path.join(PLUGIN, "wissen", "rat.md"), encoding="utf-8").read()
        for teil in ("Simon vertreten", "Was würde Simon wählen?", "Rat statt Simon"):
            self.assertIn(teil, r)


class MainNurPerPR(unittest.TestCase):
    def test_regel(self):
        g = open(os.path.join(PLUGIN, "wissen", "grundgesetz.md"), encoding="utf-8").read()
        self.assertIn("Nach `main` kommt alles ausschließlich über einen Pull Request", g)
        self.assertIn("Nie `git push` auf `main`", g)
        for datei in GRUNDGESETZ_ABSCHNITTE:
            self.assertNotIn("`main` nur für diesen Merge", open(os.path.join(PLUGIN, datei), encoding="utf-8").read())
        self.assertNotIn("`main` nur für diesen Merge", g)


class AgentenDurchhalten(unittest.TestCase):
    def test_alle_agenten_melden_unvollstaendig(self):
        for p in __import__("glob").glob(os.path.join(PLUGIN, "agents", "*.md")):
            self.assertIn("UNVOLLSTÄNDIG – erledigt", open(p, encoding="utf-8").read(), p)

    def test_hook_erkennt_unvollstaendig(self):
        import fertig_pruefung
        self.assertEqual(fertig_pruefung.unvollstaendig("Bericht …\nUNVOLLSTÄNDIG – erledigt: A – offen: B – Zwischenstand: x.md"),
                         "erledigt: A – offen: B – Zwischenstand: x.md")
        self.assertIsNone(fertig_pruefung.unvollstaendig("🟢 alles fertig"))

    def test_hook_schreibt_log_und_meldung(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude")); os.makedirs(os.path.join(d, "docs"))
        open(os.path.join(d, ".claude", "dev-team.json"), "w").write("{}")
        eingabe = {"agent_type": "dev-team:rechercheur", "cwd": d, "last_assistant_message": "Teil 1 fertig\nUNVOLLSTÄNDIG – erledigt: GitHub – offen: Reddit – Zwischenstand: r.md"}
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "fertig_pruefung.py")], input=json.dumps(eingabe),
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PROJECT_DIR": d})
        self.assertIn("frischen rechercheur", r.stdout)
        self.assertIn("⏩ | rechercheur", open(os.path.join(d, "docs", "AGENTEN_LOG.md"), encoding="utf-8").read())
