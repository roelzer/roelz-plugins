"""Commit-Prüfung: Die Sicherheits-Schranke läuft nach jedem Commit von selbst (scripts/commit_pruefung.py)."""
import json
import os
import subprocess
import sys

import pytest

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHLECHT = 'import os\n\n\ndef weg(name):\n    os.system("rm " + name)\n'


def git(ort, *args):
    subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.org", *args], cwd=ort, check=True, capture_output=True)


def haken(befehl, cwd):
    return subprocess.run(["bash", os.path.join(PLUGIN, "scripts", "commit-pruefung.sh")], text=True, capture_output=True,
                          input=json.dumps({"tool_name": "Bash", "tool_input": {"command": befehl}, "cwd": str(cwd)}),
                          env={**os.environ, "CLAUDE_PLUGIN_ROOT": PLUGIN})


@pytest.fixture
def projekt(tmp_path):
    ort = tmp_path / "mit leer"
    ort.mkdir()
    git(ort, "init", "-q", "-b", "main")
    (ort / "gut.py").write_text("x = 1\n", encoding="utf-8")
    git(ort, "add", "-A")
    git(ort, "commit", "-qm", "Start")
    return ort


def committen(ort, name, text):
    (ort / name).write_text(text, encoding="utf-8")
    git(ort, "add", "-A")
    git(ort, "commit", "-qm", name)


def test_luecke_wird_gemeldet_und_nur_einmal(projekt):
    committen(projekt, "weg.py", SCHLECHT)
    r = haken("git add -A && git commit -m x", projekt)
    assert r.returncode == 2 and "Command-Injection" in r.stderr and "weg.py" in r.stderr
    assert haken("git commit -m x", projekt).returncode == 0


def test_erster_commit_im_neuen_repo(tmp_path):
    git(tmp_path, "init", "-q")
    committen(tmp_path, "weg.py", SCHLECHT)
    assert haken("git commit -m x", tmp_path).returncode == 2


@pytest.mark.parametrize("form", ['cd "{o}" && git commit -qm x', 'git -C "{o}" commit -qm x'])
def test_anderer_ordner(projekt, tmp_path, form):
    committen(projekt, "weg.py", SCHLECHT)
    assert haken(form.format(o=projekt), tmp_path).returncode == 2


def test_mehrere_commits_in_einem_befehl(projekt):
    haken("git commit", projekt)
    committen(projekt, "weg.py", SCHLECHT)
    committen(projekt, "b.py", "y = 2\n")
    assert haken("git commit -m a; git commit -m b", projekt).returncode == 2


def test_warnung_als_hinweis(projekt):
    committen(projekt, "app.py", "import pickle\n\n\ndef lies(b):\n    return pickle.loads(b)\n")
    r = haken("git commit -m x", projekt)
    assert r.returncode == 0
    assert "Deserialisierung" in json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]


@pytest.mark.parametrize("befehl", ["git log --grep=commit", "echo commit", "git commit -m x"])
def test_ohne_neues_still(projekt, befehl):
    haken("git commit", projekt)
    r = haken(befehl, projekt)
    assert (r.returncode, r.stdout, r.stderr) == (0, "", "")


def test_ohne_git_und_kaputte_eingabe(tmp_path):
    assert haken("git commit -m x", tmp_path).returncode == 0
    r = subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "commit_pruefung.py")], input="commit{", text=True, capture_output=True)
    assert r.returncode == 0


def test_frische_einstellungsdatei_sperrt_die_schnellpruefung_nicht(projekt):
    """Gemessen 28.12.2026: Ein frischer Lauf blieb ungespeichert liegen, weil die eben angelegte Datei als „geändert“ galt."""
    (projekt / "test_gut.py").write_text("def test_x():\n    assert 1 + 1 == 2\n", encoding="utf-8")
    subprocess.run([sys.executable, os.path.join(PLUGIN, "scripts", "einstellungen.py"), "--anlegen"], cwd=projekt, check=True, capture_output=True)
    datei = projekt / ".claude" / "dev-team.json"
    assert json.loads(datei.read_text(encoding="utf-8"))["testbefehl"] == "python3 -m pytest -q"
    schnell = ["bash", os.path.join(PLUGIN, "scripts", "pruefe-tests.sh"), "--basis", "HEAD", "--schnell", "--rolle"]
    r = subprocess.run(schnell + ["solo"], cwd=projekt, text=True, capture_output=True)
    assert r.returncode == 0, r.stdout
    git(projekt, "add", "-A")
    git(projekt, "commit", "-qm", "Einstellungen")
    datei.write_text(datei.read_text(encoding="utf-8").replace("python3 -m pytest -q", "true"), encoding="utf-8")
    r = subprocess.run(schnell + ["solo"], cwd=projekt, text=True, capture_output=True)
    assert r.returncode != 0 and "nur mit Simons Freigabe" in r.stdout
