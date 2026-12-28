"""Commit-Prüfung: Die Sicherheits-Schranke läuft nach jedem Commit von selbst (scripts/commit_pruefung.py)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHLECHT = 'import os\n\n\ndef weg(name):\n    os.system("rm " + name)\n'


def git(ort, *args):
    subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.org", *args], cwd=ort, check=True, capture_output=True)


def haken(befehl, cwd):
    return subprocess.run(cwd=str(cwd), args=["bash", os.path.join(PLUGIN, "scripts", "commit-pruefung.sh")], text=True, capture_output=True,
                          input=json.dumps({"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": str(cwd)}),
                          env={**os.environ, "CLAUDE_PLUGIN_ROOT": PLUGIN, "CLAUDE_PROJECT_DIR": str(cwd)})


def committen(ort, name, text):
    (ort / name).write_text(text, encoding="utf-8")
    git(ort, "add", "-A")
    git(ort, "commit", "-qm", name)


class CommitPruefung(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.tmp = Path(t.name).resolve()
        self.projekt = self.tmp / "mit leer"
        self.projekt.mkdir()
        git(self.projekt, "init", "-q", "-b", "main")
        committen(self.projekt, "gut.py", "x = 1\n")

    def test_luecke_wird_gemeldet_und_nur_einmal(self):
        committen(self.projekt, "weg.py", SCHLECHT)
        r = haken("git add -A && git commit -m x", self.projekt)
        self.assertEqual(r.returncode, 2)
        self.assertIn("Command-Injection", r.stderr)
        self.assertIn("weg.py", r.stderr)
        self.assertEqual(haken("git commit -m x", self.projekt).returncode, 0)

    def test_erster_commit_im_neuen_repo(self):
        neu = self.tmp / "neu"
        neu.mkdir()
        git(neu, "init", "-q")
        committen(neu, "weg.py", SCHLECHT)
        self.assertEqual(haken("git commit -m x", neu).returncode, 2)

    def test_anderer_ordner(self):
        for n, form in enumerate(('cd "{o}" && git commit -qm x', 'git -C "{o}" commit -qm x')):
            committen(self.projekt, "weg%d.py" % n, SCHLECHT)
            self.assertEqual(haken(form.format(o=self.projekt), self.tmp).returncode, 2, form)

    def test_mehrere_commits_in_einem_befehl(self):
        haken("git commit", self.projekt)
        committen(self.projekt, "weg.py", SCHLECHT)
        committen(self.projekt, "b.py", "y = 2\n")
        self.assertEqual(haken("git commit -m a; git commit -m b", self.projekt).returncode, 2)

    def test_warnung_als_hinweis(self):
        committen(self.projekt, "app.py", "import pickle\n\n\ndef lies(b):\n    return pickle.loads(b)\n")
        r = haken("git commit -m x", self.projekt)
        self.assertEqual(r.returncode, 0)
        self.assertIn("Deserialisierung", json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"])

    def test_ohne_neues_still(self):
        haken("git commit", self.projekt)
        for befehl in ("git log --grep=commit", "echo commit", "git commit -m x"):
            r = haken(befehl, self.projekt)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), befehl)

    def test_commit_aus_einem_skript(self):
        haken("ls", self.projekt)
        committen(self.projekt, "weg.py", SCHLECHT)
        self.assertEqual(haken("./speichern.sh", self.projekt).returncode, 2)

    def test_ordner_in_variable_ueber_projektordner(self):
        committen(self.projekt, "weg.py", SCHLECHT)
        self.assertEqual(haken('cd "$W" && git commit -m x', self.projekt).returncode, 2)

    def test_nicht_committetes_zaehlt_nicht(self):
        haken("ls", self.projekt)
        (self.projekt / "notiz_alt.py").write_text(SCHLECHT, encoding="utf-8")
        (self.projekt / "gut.py").write_text("x = 2\n", encoding="utf-8")
        git(self.projekt, "commit", "-qm", "nur gut", "gut.py")
        r = haken("git commit -m x gut.py", self.projekt)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_fremder_code_aus_merge_und_zweigwechsel_zaehlt_nicht(self):
        o = self.projekt
        git(o, "checkout", "-qb", "arbeit")
        git(o, "checkout", "-q", "main")
        committen(o, "fremd.py", SCHLECHT)
        haken("git commit", o)
        git(o, "checkout", "-q", "arbeit")
        committen(o, "eigen.py", "y = 1\n")
        git(o, "merge", "-q", "--no-edit", "main")
        committen(o, "eigen2.py", "y = 2\n")
        self.assertEqual(haken("git merge main && git commit -m x", o).returncode, 0)

    def test_von_hand_geloester_konflikt_zaehlt(self):
        o = self.projekt
        git(o, "checkout", "-qb", "arbeit")
        committen(o, "gut.py", "x = 2\n")
        git(o, "checkout", "-q", "main")
        committen(o, "gut.py", "x = 3\n")
        haken("git commit", o)
        with self.assertRaises(subprocess.CalledProcessError):
            git(o, "merge", "arbeit")
        committen(o, "gut.py", SCHLECHT)
        self.assertEqual(haken("git commit", o).returncode, 2)

    def test_abbruch_und_zu_grosse_datei_werden_gemeldet(self):
        o = self.projekt
        haken("git commit", o)
        merker = o / ".git" / "dev-team-commit-geprueft"
        merker.write_text(merker.read_text(encoding="utf-8") + " offen", encoding="utf-8")
        self.assertIn("abgebrochen", haken("git commit", o).stdout)
        self.assertEqual(haken("git commit", o).stdout, "")
        committen(o, "riesig.py", "x = 1\n" * 200_000)
        self.assertIn("riesig.py", haken("git commit", o).stdout)

    def test_im_selben_zug_behoben(self):
        committen(self.projekt, "weg.py", SCHLECHT)
        committen(self.projekt, "weg.py", "x = 1\n")
        self.assertEqual(haken("git commit; git commit", self.projekt).returncode, 0)

    def test_amend_und_cherry_pick(self):
        o = self.projekt
        haken("git commit", o)
        (o / "gut.py").write_text(SCHLECHT, encoding="utf-8")
        git(o, "commit", "-qa", "--amend", "-m", "neu")
        self.assertEqual(haken("git commit --amend", o).returncode, 2)
        git(o, "checkout", "-qb", "b2")
        committen(o, "zwei.py", SCHLECHT)
        git(o, "checkout", "-q", "main")
        haken("git commit", o)
        git(o, "cherry-pick", "b2")
        self.assertEqual(haken("git cherry-pick b2", o).returncode, 2)

    def test_ohne_git_und_kaputte_eingabe(self):
        self.assertEqual(haken("git commit -m x", self.tmp).returncode, 0)
        r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "commit_pruefung.py")], input="commit{", text=True,
                           capture_output=True)
        self.assertEqual(r.returncode, 0)

    def test_frische_einstellungsdatei_sperrt_die_schnellpruefung_nicht(self):
        """Gemessen 28.12.2026: Ein frischer Lauf blieb ungespeichert liegen, weil die eben angelegte Datei als „geändert“ galt."""
        o = self.projekt
        (o / "test_gut.py").write_text("def test_x():\n    assert 1 + 1 == 2\n", encoding="utf-8")
        subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "einstellungen.py"), "--anlegen"], cwd=o, check=True,
                       capture_output=True)
        datei = o / ".claude" / "dev-team.json"
        self.assertEqual(json.loads(datei.read_text(encoding="utf-8"))["testbefehl"], "python3 -m pytest -q")
        schnell = ["bash", os.path.join(PLUGIN, "scripts", "pruefe-tests.sh"), "--basis", "HEAD", "--schnell", "--rolle", "solo"]
        r = subprocess.run(schnell, cwd=o, text=True, capture_output=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        git(o, "add", "-A")
        git(o, "commit", "-qm", "Einstellungen")
        datei.write_text(datei.read_text(encoding="utf-8").replace("python3 -m pytest -q", "true"), encoding="utf-8")
        r = subprocess.run(schnell, cwd=o, text=True, capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("nur mit Simons Freigabe", r.stdout)
        # auch nicht über den Umweg löschen, committen, neu anlegen
        git(o, "rm", "-qf", ".claude/dev-team.json")
        git(o, "commit", "-qm", "weg")
        datei.parent.mkdir(exist_ok=True)
        datei.write_text('{"testbefehl": "python3 -m pytest -q"}', encoding="utf-8")
        r = subprocess.run(schnell, cwd=o, text=True, capture_output=True)
        self.assertIn("nur mit Simons Freigabe", r.stdout)


if __name__ == "__main__":
    unittest.main()
