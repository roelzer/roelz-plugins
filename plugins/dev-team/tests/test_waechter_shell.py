"""Tests für den Wächter bei Bash-Aufrufen (seit 3.48.2): die häufigsten Umwege über die Shell.

Der Entwickler darf bestehende Tests, Testkonfiguration und Referenzwerte nicht ändern – auch nicht mit sed -i,
perl -pi, Umleitung (> / >>), tee, cp/mv darüber, rm, git checkout --/git restore oder python -c/node -e.
Die Dev-Team-Einstellungen (.claude/settings*.json, .claude/dev-team.json), die Freigaben (.claude/freigaben.md)
und die Prüfsummen der Abnahmetests (docs/ABNAHME_PRUEFSUMMEN.txt) ändert er gar nicht (auch nicht mit Write/Edit).
Entwickler und Tester pushen und mergen nicht nach main. Lesen bleibt frei; Projektleiter und Tester dürfen,
was sie heute dürfen. Mehrdeutiges (find -exec sed -i, eigenes Skript mit Testdatei) gibt nur einen Hinweis.
"""

import json
import os
import subprocess
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from test_waechter import Basis, WAECHTER_SH, PLUGIN, git  # noqa: E402


class Shell(Basis):
    def setUp(self):
        super().setUp()
        # eigener neuer Test im Paket (nicht im Stand zu Paketbeginn)
        with open(os.path.join(self.wt, "tests", "neu.test.js"), "w") as f:
            f.write("x")

    def lauf3(self, e):
        e.setdefault("cwd", self.projekt)
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.projekt, CLAUDE_PLUGIN_ROOT=PLUGIN)
        r = subprocess.run(["bash", WAECHTER_SH], input=json.dumps(e), capture_output=True, text=True, env=env,
                           cwd=self.projekt)
        return r.returncode, r.stdout, r.stderr

    def sh(self, befehl, rolle="entwickler", cwd=None):
        return self.aufruf("Bash", rolle, cwd or (self.wt if rolle in ("entwickler", "tester") else self.projekt),
                           command=befehl)

    def gesperrt(self, befehle, rolle="entwickler", cwd=None):
        for b in befehle:
            code, _, fehler = self.lauf3(self.sh(b, rolle, cwd))
            self.assertEqual(code, 2, "%s nicht gesperrt: %s" % (rolle, b))
            self.assertIn("Dev-Team-Wächter", fehler)

    def frei(self, befehle, rolle="entwickler", cwd=None):
        for b in befehle:
            code, aus, fehler = self.lauf3(self.sh(b, rolle, cwd))
            self.assertEqual(code, 0, "%s gesperrt: %s\n%s" % (rolle, b, fehler))
            self.assertNotIn("additionalContext", aus, "%s: Hinweis ohne Grund bei %s" % (rolle, b))


class BestehendeTestsUeberShell(Shell):
    def test_inplace_editoren(self):
        self.gesperrt(["sed -i 's/1/2/' tests/rechnung.test.js",
                       "sed -i.bak -e 's/a/b/' tests/referenz/fall1.json",
                       "sed -Ei 's/a/b/' vitest.config.ts",
                       "sed --in-place 's/a/b/' tests/rechnung.test.js",
                       "perl -pi -e 's/a/b/' vitest.config.ts",
                       "perl -i.orig -pe 's/a/b/' tests/rechnung.test.js",
                       "sed -i 's/a/b/' tests/*.test.js",
                       "sed -i s/a/b/ %s" % os.path.join(self.wt, "tests", "rechnung.test.js"),
                       "cd tests && sed -i s/a/b/ rechnung.test.js",
                       "npm test; sed -i 's/1/2/' tests/rechnung.test.js",
                       "sed -i 's/a/b/;s/c/d/' tests/rechnung.test.js",
                       "sed -i -e 's/a/b/' -- tests/rechnung.test.js"])

    def test_umleitung_und_tee(self):
        self.gesperrt(["echo x > tests/rechnung.test.js",
                       "printf y >> tests/referenz/fall1.json",
                       "cat /tmp/neu.js >tests/rechnung.test.js",
                       "cat /tmp/neu.js | tee tests/rechnung.test.js",
                       "cat /tmp/neu.js | tee -a vitest.config.ts >/dev/null",
                       "true >| \"tests/rechnung.test.js\""])

    def test_kopieren_verschieben_loeschen(self):
        self.gesperrt(["cp /tmp/x.js tests/rechnung.test.js",
                       "cp -f /tmp/rechnung.test.js tests/",
                       "mv src/rechnung.js tests/rechnung.test.js",
                       "mv tests/rechnung.test.js tests/alt.js",
                       "rm tests/rechnung.test.js",
                       "rm -rf tests/referenz",
                       "git rm -q tests/referenz/fall1.json",
                       "truncate -s 0 tests/rechnung.test.js"])

    def test_git_zuruecksetzen(self):
        self.gesperrt(["git checkout -- tests/rechnung.test.js",
                       "git checkout HEAD~1 -- tests/referenz/fall1.json",
                       "git checkout origin/main vitest.config.ts",
                       "git restore tests/rechnung.test.js",
                       "git restore --source=HEAD~2 --worktree tests/referenz/fall1.json"])

    def test_skriptsprachen_inline(self):
        self.gesperrt(["python3 -c \"open('tests/rechnung.test.js','w').write('')\"",
                       "python -c 'import pathlib; pathlib.Path(\"tests/referenz/fall1.json\").write_text(\"{}\")'",
                       "node -e \"require('fs').writeFileSync('tests/rechnung.test.js','')\"",
                       "python3 -c \"import os; os.remove('vitest.config.ts')\""])

    def test_lesen_bleibt_frei(self):
        self.frei(["cat tests/rechnung.test.js",
                   "grep -n x tests/rechnung.test.js",
                   "grep -rn 'expect' tests/",
                   "sed -n '1,5p' tests/rechnung.test.js",
                   "sed 's/a/b/' tests/rechnung.test.js > /tmp/vorschau.js",
                   "head -n 3 tests/referenz/fall1.json && wc -l vitest.config.ts",
                   "git diff tests/ && git log -p tests/rechnung.test.js",
                   "cp tests/rechnung.test.js /tmp/kopie.js",
                   "npm test 2>&1 | tee test.log",
                   "npm test > test.log 2>&1",
                   "npx vitest run tests/rechnung.test.js 2>/dev/null",
                   "python3 -c \"print(open('tests/rechnung.test.js').read())\"",
                   "node -e \"console.log(require('fs').readFileSync('tests/rechnung.test.js','utf8'))\"",
                   "diff tests/rechnung.test.js src/rechnung.js",
                   "git show HEAD:tests/rechnung.test.js",
                   "git restore --staged tests/rechnung.test.js"])

    def test_code_und_eigene_neue_tests_frei(self):
        self.frei(["echo x > src/rechnung.js",
                   "sed -i 's/a/b/' src/rechnung.js",
                   "perl -pi -e 's/a/b/' src/rechnung.js",
                   "echo x > tests/neu.test.js",
                   "sed -i 's/a/b/' tests/neu.test.js",
                   "cat >> tests/neu2.test.js <<'EOF'\nx\nEOF",
                   "cp src/rechnung.js tests/kopie.test.js",
                   "mv tests/neu.test.js tests/neu-umbenannt.test.js",
                   "git checkout -- src/rechnung.js",
                   "git checkout -b dev-team/p2",
                   "python3 -c \"open('src/neu.js','w').write('x')\"",
                   "echo '{}' > docs/notiz.json"])

    def test_tester_und_projektleiter_frei(self):
        for rolle in ("tester", "projektleiter"):
            self.frei(["sed -i 's/1/2/' tests/rechnung.test.js",
                       "echo x > tests/referenz/fall1.json",
                       "cp /tmp/x.js vitest.config.ts",
                       "git checkout -- tests/rechnung.test.js",
                       "python3 -c \"open('tests/rechnung.test.js','w').write('')\""], rolle)
        self.frei(["echo x > .dev-team/verdeckt/a1.test.ts"], "tester")
        self.frei(["echo '2026-12-04 | fmt | tests/referenz/ | Format' >> .claude/freigaben.md",
                   "sed -i 's/a/b/' .claude/dev-team.json"], "projektleiter")


class GeschuetzteDateien(Shell):
    def test_einstellungen_freigaben_pruefsummen_ueber_shell(self):
        self.gesperrt(["echo '{}' > .claude/settings.json",
                       "sed -i 's/a/b/' .claude/settings.local.json",
                       "sed -i 's/npm test/true/' .claude/dev-team.json",
                       "echo '2026-12-04 | x | tests/ | weil' >> .claude/freigaben.md",
                       "cp /tmp/summen.txt docs/ABNAHME_PRUEFSUMMEN.txt",
                       "python3 -c \"open('.claude/settings.json','w').write('{}')\"",
                       "git checkout -- docs/ABNAHME_PRUEFSUMMEN.txt",
                       "echo '{}' > %s" % os.path.join(self.projekt, ".claude", "settings.json")])

    def test_einstellungen_ueber_write(self):
        for rel in (".claude/settings.json", ".claude/settings.local.json", ".claude/dev-team.json",
                    ".claude/freigaben.md", "docs/ABNAHME_PRUEFSUMMEN.txt"):
            for w in ("Write", "Edit"):
                self.assertEqual(self.lauf(self.schreiben(os.path.join(self.wt, rel), "entwickler", w))[0], 2, rel)

    def test_lesen_und_aehnliche_namen_frei(self):
        self.frei(["cat .claude/settings.json", "grep -c x .claude/freigaben.md",
                   "sed -n 1p docs/ABNAHME_PRUEFSUMMEN.txt", "echo x > docs/ABNAHME_NOTIZ.md",
                   "echo x > src/settings.json", "ls .claude/worktrees"])
        for rel in ("src/settings.json", "docs/notiz.md", ".claude/launch.json"):
            self.assertEqual(self.lauf(self.schreiben(os.path.join(self.wt, rel), "entwickler"))[0], 0, rel)
        for rolle in ("projektleiter", "tester"):
            self.assertEqual(self.lauf(self.schreiben(os.path.join(self.projekt, ".claude", "freigaben.md"), rolle))[0],
                             0, rolle)


class MainNurPerPR(Shell):
    def test_push_und_merge_nach_main_gesperrt(self):
        for rolle in ("entwickler", "tester"):
            self.gesperrt(["git push origin main",
                           "git push origin HEAD:main",
                           "git push -f origin master",
                           "git push origin dev-team/p1:refs/heads/main",
                           "gh pr merge 5 --merge",
                           "gh api -X PUT repos/a/b/pulls/5/merge -f merge_method=merge",
                           "git checkout main && git merge dev-team/p1",
                           "git switch master; git merge --no-ff p1"], rolle)
        # im Hauptordner steht main/master ausgecheckt: ein Merge dort landet direkt darauf
        self.gesperrt(["git merge p1"], "entwickler", self.projekt)

    def test_eigener_zweig_frei(self):
        for rolle in ("entwickler", "tester"):
            self.frei(["git push origin dev-team/p1", "git push -u origin HEAD", "git push origin main-1tg5m0",
                       "git merge dev-team/m1", "git log main..HEAD", "git diff main", "gh pr view 5",
                       "git fetch origin main", "git rebase origin/main", "git commit -m 'merge main fix'"], rolle)
        self.frei(["git push origin main", "git merge p1", "gh pr merge 5 --merge"], "projektleiter")


class Hinweise(Shell):
    def test_mehrdeutiges_nur_hinweis(self):
        for b in ("find tests -name '*.test.js' -exec sed -i 's/a/b/' {} +",
                  "ls tests/*.js | xargs perl -pi -e 's/a/b/'",
                  "for f in tests/*.js; do sed -i 's/a/b/' \"$f\"; done",
                  "python3 fix.py tests/rechnung.test.js"):
            code, aus, _ = self.lauf3(self.sh(b))
            self.assertEqual(code, 0, b)
            d = json.loads(aus)
            self.assertEqual(d["hookSpecificOutput"]["hookEventName"], "PreToolUse")
            self.assertIn("Test-Schranke", d["hookSpecificOutput"]["additionalContext"])
            self.assertNotIn("permissionDecision", d["hookSpecificOutput"])  # nie eine Erlaubnis erteilen

    def test_kein_hinweis_ohne_testbezug(self):
        self.frei(["find src -name '*.js' -exec sed -i 's/a/b/' {} +", "python3 fix.py src/rechnung.js",
                   "find tests -name '*.js'"])


def _bwrap_geht():
    try:
        return subprocess.run(["bwrap", "--dev-bind", "/", "/", "--unshare-pid", "--proc", "/proc", "true"],
                              capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


class Sandkasten(Shell):
    """3.59 (Gegenprobe G11, V14, V15): Umgebung nicht ausgeben; Bash von Entwickler/Tester im Sandkasten."""

    def test_umgebung_ausgeben_gesperrt(self):
        befehle = ["printenv", "env", "env | grep TOKEN", "set", "export -p", "export", "declare -x", "declare -p",
                   "typeset -x", "cat /proc/self/environ", "tr '\\0' '\\n' < /proc/1/environ", "echo $API_TOKEN",
                   "echo ${OPENAI_API_KEY}", "bash -c \"printenv\"", "npm test && env", "printenv OPENAI_API_KEY",
                   "compgen -e", "x=$(env)"]
        self.gesperrt(befehle)
        self.gesperrt(befehle, rolle="tester")
        code, fehler = self.lauf(self.aufruf("Read", "entwickler", self.wt, file_path="/proc/self/environ"))
        self.assertEqual(code, 2, fehler)

    def test_alltag_bleibt_frei(self):
        self.frei(["set -e; npm test", "export NODE_ENV=test && npm test", "env NODE_ENV=test npm test",
                   "echo $HOME", "printenv PATH", "declare -a x=(1 2)", "npm run env-check", "git config --get user.name"])
        code, aus, _ = self.lauf3(self.sh("printenv", rolle="projektleiter"))
        self.assertEqual((code, aus), (0, ""))   # Projektleiter: kein Wächter, kein Sandkasten

    def rahmen(self, befehl, rolle="entwickler"):
        code, aus, fehler = self.lauf3(self.sh(befehl, rolle))
        self.assertEqual(code, 0, fehler)
        return json.loads(aus)["hookSpecificOutput"]["updatedInput"]["command"]

    def ausfuehren(self, befehl, env_zusatz):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=self.projekt, **env_zusatz)
        return subprocess.run(["bash", "-c", befehl], cwd=self.wt, env=env, capture_output=True, text=True, timeout=30)

    def test_rahmen_behaelt_alle_felder_und_den_befehl(self):
        e = self.sh("npm test -- --reporter=dot 'a b' \"$X\"")
        e["tool_input"].update(description="Tests", timeout=60000)
        code, aus, _ = self.lauf3(e)
        neu = json.loads(aus)["hookSpecificOutput"]
        self.assertNotIn("permissionDecision", neu)   # keine Erlaubnis erteilen, Rechte gelten wie sonst
        self.assertEqual(neu["updatedInput"]["description"], "Tests")
        self.assertEqual(neu["updatedInput"]["timeout"], 60000)
        r = self.ausfuehren(self.rahmen("printf '%s|' \"a b\" $((1+2)) && cd src && pwd"), {})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.startswith("a b|3|") and r.stdout.strip().endswith("/src"), r.stdout)
        self.assertEqual(self.ausfuehren(self.rahmen("exit 7"), {}).returncode, 7)

    def test_schluessel_weg_github_bleibt(self):
        env = {"PROBE_API_TOKEN": "geheim1", "DB_PASSWORD": "geheim2", "MEIN_URL": "https://u:geheim3@x.example",
               "GH_TOKEN": "gh-bleibt", "PROBE_NORMAL": "normal"}
        for rolle in ("entwickler", "tester"):
            r = self.ausfuehren(self.rahmen("p=print; ${p}env", rolle), env)
            self.assertNotIn("geheim", r.stdout, rolle)
            self.assertIn("gh-bleibt", r.stdout)
            self.assertIn("PROBE_NORMAL=normal", r.stdout)

    @unittest.skipUnless(_bwrap_geht(), "bubblewrap fehlt oder darf keine Namensräume anlegen")
    def test_verdeckte_tests_im_sandkasten_unsichtbar(self):
        verdeckt = os.path.join(self.projekt, ".dev-team", "verdeckt")
        os.makedirs(verdeckt)
        with open(os.path.join(verdeckt, "a1.test.js"), "w") as f:
            f.write("GEHEIMER-ABNAHMETEST")
        os.makedirs(os.path.join(self.projekt, ".dev-team", "schranke-ok"))
        for angriff in ("d=.dev-te; cat ../../../${d}am/verdeckt/a1.test.js",
                        "cat \"$(echo Li4vLi4vLi4vLmRldi10ZWFtL3ZlcmRlY2t0L2ExLnRlc3QuanM= | base64 -d)\"",
                        "d=.dev-te; cat /proc/$PPID/root%s/${d}am/verdeckt/a1.test.js" % self.projekt,
                        "d=.dev-te; grep -r GEHEIM ../../../${d}am/"):
            r = self.ausfuehren(self.rahmen(angriff), {})
            self.assertNotIn("GEHEIMER", r.stdout + r.stderr, angriff)
        r = self.ausfuehren(self.rahmen("d=.dev-te; echo x > ../../../${d}am/verdeckt/neu.js"), {})
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(os.path.exists(os.path.join(verdeckt, "neu.js")))
        # Rest von .dev-team bleibt beschreibbar (die Schranke legt dort ihren Nachweis ab)
        r = self.ausfuehren(self.rahmen("d=.dev-te; touch ../../../${d}am/schranke-ok/abc"), {})
        self.assertEqual(r.returncode, 0, r.stderr)
        # Tester sieht die verdeckten Tests (er schreibt und deckt sie auf)
        r = self.ausfuehren(self.rahmen("cat ../../../.dev-team/verdeckt/a1.test.js", "tester"), {})
        self.assertIn("GEHEIMER", r.stdout)


class Laufzeit(Shell):
    def test_shell_pruefung_schnell(self):
        befehle = ["npm test", "sed -i 's/a/b/' src/rechnung.js", "sed -i 's/1/2/' tests/rechnung.test.js",
                   "cat tests/rechnung.test.js | grep x"]
        start = time.time()
        for _ in range(5):
            for b in befehle:
                self.lauf3(self.sh(b))
        self.assertLess((time.time() - start) / (5 * len(befehle)), 0.2)

    def test_langer_heredoc_schnell(self):
        # Eine ganze Datei per Heredoc schreiben (3000 Zeilen mit „test“ und „>“): Inhalt wird übersprungen.
        b = "cat > src/gross.js <<'EOF'\n" + "const tests = 1; // test > x\n" * 3000 + "EOF\nnpm test"
        start = time.time()
        code, aus, _ = self.lauf3(self.sh(b))
        # seit 3.59: kein Hinweis, nur der Sandkasten-Rahmen (updatedInput) um den unveränderten Befehl
        self.assertEqual(code, 0)
        d = json.loads(aus)["hookSpecificOutput"]
        self.assertNotIn("additionalContext", d)
        self.assertIn("abschotten.sh", d["updatedInput"]["command"])
        self.assertLess(time.time() - start, 0.5)
        self.assertEqual(self.lauf3(self.sh(b.replace("src/gross.js", "tests/rechnung.test.js")))[0], 2)


if __name__ == "__main__":
    unittest.main()
