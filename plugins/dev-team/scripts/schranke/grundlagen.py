"""Test-Schranke: Git- und Datei-Hilfen, Ergebnis-Sammlung, Bereiche (bereiche.py) und Konfiguration."""

import importlib.util
import json
import os
import re
import shutil
import subprocess


HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # scripts/, nicht schranke/
PLUGIN = os.path.dirname(HIER)

_spec = importlib.util.spec_from_file_location("bereiche", os.path.join(HIER, "bereiche.py"))
bereiche = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bereiche)


def sh(befehl, cwd, check=False):
    if isinstance(befehl, str) and os.name == "nt" and shutil.which("bash"):
        befehl = [shutil.which("bash"), "-c", befehl]  # Windows: Testbefehle wie in Git Bash, nicht cmd.exe
    r = subprocess.run(befehl, cwd=cwd, shell=isinstance(befehl, str), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError("%s: %s" % (befehl, r.stderr.strip()))
    return r


def git(cwd, *args):
    return sh(["git", *args], cwd, check=True).stdout


class Ergebnis:
    def __init__(self):
        self.fehler, self.warnungen, self.ok = [], [], []

    def f(self, t): self.fehler.append(t)
    def w(self, t): self.warnungen.append(t)
    def o(self, t): self.ok.append(t)


def lade_team():
    with open(os.path.join(PLUGIN, "team.json"), encoding="utf-8") as f:
        return json.load(f)


def lade_konfig(wurzel, hauptordner):
    for ordner in (wurzel, hauptordner):
        pfad = os.path.join(ordner, ".claude", "dev-team.json")
        if os.path.isfile(pfad):
            with open(pfad, encoding="utf-8") as f:
                return json.load(f), pfad
    return None, None


def git_datei_text(wurzel, commit, pfad):
    r = sh(["git", "show", "%s:%s" % (commit, pfad)], wurzel)
    return r.stdout if r.returncode == 0 else None


def datei_text(wurzel, pfad):
    try:
        with open(os.path.join(wurzel, pfad), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return None


MANIFESTE = re.compile(r"(^|/)(package\.json|package-lock\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|"
                       r"bun\.lockb?|requirements[^/]*\.txt|pyproject\.toml|uv\.lock|poetry\.lock|Pipfile(\.lock)?|"
                       r"[^/]+\.(csproj|fsproj|vbproj)|Directory\.Packages\.props|\.npmrc|\.yarnrc(\.yml)?|"
                       r"pip\.conf|pip\.ini|uv\.toml|nuget\.config|Cargo\.toml|go\.mod)$", re.IGNORECASE)


def aenderungen(wurzel, basis):
    """Liste (status, pfad) gegenüber basis inkl. nicht committeter und neuer Dateien."""
    liste = []
    for zeile in git(wurzel, "diff", "--name-status", "--no-renames", basis).splitlines():
        teile = zeile.split("\t")
        if len(teile) >= 2:
            liste.append((teile[0][0], teile[-1]))
    for pfad in git(wurzel, "ls-files", "--others", "--exclude-standard").splitlines():
        if pfad.strip():
            liste.append(("A", pfad.strip()))
    return liste


def neue_zeilen(wurzel, basis, pfad):
    if not os.path.exists(os.path.join(wurzel, pfad)):
        return []
    r = sh(["git", "diff", "--no-color", "-U0", basis, "--", pfad], wurzel)
    zeilen = [z[1:] for z in r.stdout.splitlines() if z.startswith("+") and not z.startswith("+++")]
    if not zeilen:  # unversionierte neue Datei
        status = sh(["git", "ls-files", "--error-unmatch", pfad], wurzel)
        if status.returncode != 0:
            with open(os.path.join(wurzel, pfad), encoding="utf-8", errors="replace") as f:
                zeilen = f.read().splitlines()
    return zeilen
