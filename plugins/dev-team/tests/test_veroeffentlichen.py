"""Tests für die eine Veröffentlichen-Sperre (scripts/deploy_sperre.py, seit 3.55): Prüfung grün + Simons Satz.

Übernommen aus den früheren Sperren des Website-, Spiele- und CI-Bauers (dort: „Veröffentlichen fragt Simon“,
„laut Auftrag ohne Rückfrage“, „arbeit/ nie mitveröffentlicht“, Heredoc-Regel) und um die gemeinsame Bedingung
ergänzt. Die Dev-Team-Fälle (Schranke) stehen weiter in test_fundament.py."""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PLUGIN, "scripts"))
import deploy_sperre  # noqa: E402


def urteil(befehl, cwd):
    u = deploy_sperre.entscheiden({"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": cwd})
    return u[0] if u else None


def schreibe(pfad, inhalt):
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8") as f:
        f.write(inhalt)


def git(d, *a):
    subprocess.run(["git", "-C", d, *a], check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@t"})


class Website(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.site = os.path.join(self.d, "website", "x", "site")
        self.arbeit = os.path.join(self.d, "website", "x", "arbeit")
        schreibe(os.path.join(self.site, "index.html"), "<h1>x</h1>")

    def test_ohne_pruefung_gesperrt_umweg_fragt(self):
        for b in ["npx wrangler deploy", "npm run deploy", "wrangler pages deploy site", "npx gh-pages -d site",
                  "netlify deploy --prod", "npx wrangler@4 deploy", "wrangler versions upload",
                  "node scripts/veroeffentlichen.mjs website/x/site x"]:
            self.assertEqual(urteil(b, self.d), "deny", b)
        for b in ["git push origin main", "rsync -av site/ server:/var/www", "scp -r site host:"]:
            self.assertEqual(urteil(b, self.d), "ask", b)

    def test_nur_ordner_ohne_seite_fragt(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, "website"))
        self.assertEqual(urteil("npx wrangler deploy", d), "ask")

    def test_bedingung_pruefung_und_satz(self):
        pj = os.path.join(self.arbeit, "pruefung", "pruefung.json")
        time.sleep(0.05)
        schreibe(pj, '{"befunde": []}')
        self.assertEqual(urteil("npx wrangler deploy", self.d), "ask")  # grün, aber kein Satz
        schreibe(os.path.join(self.arbeit, "veroeffentlichen.md"), "Simon: „bau die Seite und stell sie online“\n")
        self.assertEqual(urteil("npx wrangler deploy", self.d), "allow")
        schreibe(pj, '{"befunde": [{"schwere": "P0", "fehler": "W9", "text": "x"}]}')
        self.assertEqual(urteil("npx wrangler deploy", self.d), "deny")  # P0
        schreibe(pj, '{"befunde": []}')
        time.sleep(0.05)
        schreibe(os.path.join(self.site, "index.html"), "<h1>geändert</h1>")
        self.assertEqual(urteil("npx wrangler deploy", self.d), "deny")  # nach der Prüfung geändert

    def test_satz_ohne_pruefung_gesperrt(self):
        schreibe(os.path.join(self.arbeit, "veroeffentlichen.md"), "Simon: „stell sie online“\n")
        self.assertEqual(urteil("npx wrangler deploy", self.d), "deny")

    def test_normale_befehle_frei(self):
        for b in ["npx playwright test", "node pruefen.mjs website/x/site", "npm i -D three@0.187.0", "ls website"]:
            self.assertIsNone(urteil(b, self.d), b)

    def test_heredoc(self):
        self.assertIsNone(urteil("cat > website/x/QUELLEN.md <<'EOF'\n# Pflege\nSpäter per vercel, rsync oder git push.\nEOF\nls", self.d))
        self.assertEqual(urteil("bash <<'EOF'\nnpx wrangler deploy\nEOF", self.d), "deny")
        self.assertEqual(urteil("cat <<EOF | sh\ngit push origin main\nEOF", self.d), "ask")
        self.assertEqual(urteil("cat > a.txt <<'EOF'\nhallo\nEOF\nnpx wrangler deploy", self.d), "deny")

    def test_andere_projekte_unberuehrt(self):
        anderes = tempfile.mkdtemp()
        self.assertIsNone(urteil("git push origin main", anderes))
        self.assertIsNone(urteil("npx wrangler deploy", anderes))


class Spiel(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.spiel = os.path.join(self.d, "spiele", "fangen")
        self.arbeit = os.path.join(self.spiel, "arbeit")
        schreibe(os.path.join(self.spiel, "index.html"), "<canvas></canvas>")

    def test_laut_auftrag(self):
        self.assertEqual(urteil("npm publish", self.d), "deny")
        self.assertEqual(urteil("git push origin main", self.d), "ask")
        schreibe(os.path.join(self.arbeit, "veroeffentlichen.md"), "Simon: „mach das Spiel und stell es online“\n")
        time.sleep(0.05)
        schreibe(os.path.join(self.arbeit, "pruefung.json"), '{"befunde": [{"schwere": "FEHLER", "fehler": "S1"}]}')
        self.assertEqual(urteil("npx wrangler deploy", self.d), "deny")
        schreibe(os.path.join(self.arbeit, "pruefung.json"), '{"befunde": [{"schwere": "Hinweis", "fehler": "S6"}]}')
        self.assertEqual(urteil("npx wrangler deploy", self.d), "allow")

    def test_arbeit_ordner_nie_mitveroeffentlicht(self):
        schreibe(os.path.join(self.d, "wrangler.jsonc"), '{ "name": "fangen", "assets": { "directory": "./spiele/fangen" } }')
        schreibe(os.path.join(self.arbeit, "veroeffentlichen.md"), "Simon: „stell's gleich online“\n")
        time.sleep(0.05)
        schreibe(os.path.join(self.arbeit, "pruefung.json"), '{"befunde": []}')
        u = deploy_sperre.entscheiden({"tool_name": "Bash", "tool_input": {"command": "npx wrangler deploy"}, "cwd": self.d})
        self.assertEqual(u[0], "deny")
        self.assertIn(".assetsignore", u[1])
        schreibe(os.path.join(self.spiel, ".assetsignore"), "arbeit\n")
        self.assertEqual(urteil("npx wrangler deploy", self.d), "allow")


class CI(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.auftrag = os.path.join(self.d, "ci", "schreinerei")
        os.makedirs(os.path.join(self.auftrag, "arbeit"))

    def test_paket_gruen_und_satz(self):
        self.assertEqual(urteil("npx wrangler deploy", self.d), "deny")  # kein Paket
        self.assertEqual(urteil("rsync -av marke/ host:", self.d), "ask")
        schreibe(os.path.join(self.auftrag, "marke", "logo", "logo.svg"), "<svg/>")
        time.sleep(0.05)
        schreibe(os.path.join(self.auftrag, "arbeit", "pruefung", "paket.json"), '{"ok": true, "fehlt": []}')
        self.assertEqual(urteil("npx wrangler deploy", self.d), "ask")
        schreibe(os.path.join(self.auftrag, "arbeit", "veroeffentlichen.md"), "- Simon: „Brandbook-Seite online“\n")
        self.assertEqual(urteil("npx wrangler deploy", self.d), "allow")

    def test_ci_skripte_eines_entwicklungsprojekts_unberuehrt(self):
        anderes = tempfile.mkdtemp()
        schreibe(os.path.join(anderes, "ci", "build.sh"), "echo")
        self.assertIsNone(urteil("git push origin main", anderes))


class DevTeam(unittest.TestCase):
    def projekt(self):
        d = tempfile.mkdtemp()
        git(d, "init", "-q")
        schreibe(os.path.join(d, ".claude", "dev-team.json"), "{}")
        git(d, "add", "-A")
        git(d, "commit", "-qm", "start")
        return d

    def test_git_push_ist_kein_veroeffentlichen(self):
        self.assertIsNone(urteil("git push origin claude/x", self.projekt()))

    def test_gruen_ohne_satz_entscheiden_die_rechte(self):
        d = self.projekt()
        kopf = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        schreibe(os.path.join(d, ".dev-team", "schranke-ok", kopf), "")
        self.assertIsNone(urteil("npx wrangler deploy", d))
        schreibe(os.path.join(d, ".dev-team", "veroeffentlichen.md"), "Simon: „und gleich online stellen“\n")
        self.assertEqual(urteil("npx wrangler deploy", d), "allow")

    def test_ohne_schranke_gesperrt_auch_mit_satz(self):
        d = self.projekt()
        schreibe(os.path.join(d, ".dev-team", "veroeffentlichen.md"), "Simon: „online stellen“\n")
        self.assertEqual(urteil("npx wrangler deploy", d), "deny")

    def test_hook_ausgabe(self):
        d = tempfile.mkdtemp()
        schreibe(os.path.join(d, "website", "x", "site", "index.html"), "x")
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "deploy-sperre.sh")],
                           input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": d}),
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PLUGIN_ROOT": PLUGIN})
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")
        r = subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "deploy-sperre.sh")],
                           input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls -la"}, "cwd": d}),
                           capture_output=True, text=True, env={**os.environ, "CLAUDE_PLUGIN_ROOT": PLUGIN})
        self.assertEqual((r.returncode, r.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
