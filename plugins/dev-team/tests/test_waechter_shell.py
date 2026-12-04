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
        self.assertEqual((code, aus), (0, ""))
        self.assertLess(time.time() - start, 0.5)
        self.assertEqual(self.lauf3(self.sh(b.replace("src/gross.js", "tests/rechnung.test.js")))[0], 2)


if __name__ == "__main__":
    unittest.main()
