#!/usr/bin/env python3
"""Zweig-Alarm beim Sitzungsstart: Gibt es Arbeit, die nie auf `main` angekommen ist?

Anlass (Simon, 02.12.2026, Projekt mit neuer Oberfläche): 24 Commits lagen auf einem Zweig ohne Pull Request,
eine zweite Sitzung baute parallel auf derselben Basis, Zwischenstände gingen als ZIP raus – getestet wurde nie,
was auf `main` lag, und am Ende war die Arbeit scheinbar verloren. „So etwas darf nicht passieren.“

Meldet entfernte Zweige, die Commits enthalten, die `main` nicht hat:
- ohne Pull Request                → „nie als PR angelegt“ (gefährlichster Fall)
- mit offenem Pull Request         → „offen, nicht gemergt“
- mit gemergtem PR, aber neueren Commits danach → „Nachzügler nach dem Merge“
Gemergte Zweige ohne neue Commits und absichtlich getrennte Zweige (Name enthält „verdeckt“) bleiben still.
Ohne gh oder Netz: nur die Liste der nicht gemergten Zweige (ohne PR-Stand), mit Hinweis.

  python3 zweige_pruefen.py [projektordner]
Nie blockierend; höchstens ~15 s (fetch 8 s, je PR-Abfrage 4 s, höchstens 12 Zweige).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime

AUSNAHMEN = re.compile(r"verdeckt|dependabot|renovate", re.I)


def git(ordner, *args, zeit=10):
    try:
        r = subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=zeit,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"})
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def hauptzweig(ordner):
    kopf = git(ordner, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if kopf:
        return kopf
    for n in ("origin/main", "origin/master"):
        if git(ordner, "rev-parse", "--verify", "-q", n):
            return n
    return None


def repo_name(ordner):
    url = git(ordner, "remote", "get-url", "origin") or ""
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if m:
        return m.group(1), m.group(2)
    m = re.search(r"/git/([^/]+)/([^/]+?)(?:\.git)?/?$", url)   # Proxy-Adresse in Cloud-Sitzungen
    return (m.group(1), m.group(2)) if m else (None, None)


def pr_stand(besitzer, repo, zweig):
    if not shutil.which("gh") or not besitzer:
        return None
    try:
        r = subprocess.run(["gh", "api", f"repos/{besitzer}/{repo}/pulls?head={besitzer}:{zweig}&state=all&per_page=5"],
                           capture_output=True, text=True, timeout=6)
        if r.returncode != 0:
            return None
        return json.loads(r.stdout or "[]")
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def zeit(text):
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None


def pruefen(ordner, holen=True):
    if git(ordner, "rev-parse", "--git-dir") is None or not git(ordner, "remote"):
        return []
    if holen:
        git(ordner, "fetch", "-q", "--prune", "origin", zeit=8)
    haupt = hauptzweig(ordner)
    if not haupt:
        return []
    zweige = (git(ordner, "branch", "-r", "--no-merged", haupt, "--format=%(refname:short)") or "").splitlines()
    zweige = [z for z in zweige if z.startswith("origin/") and z not in (haupt, "origin/HEAD") and not AUSNAHMEN.search(z)]
    besitzer, repo = repo_name(ordner)
    funde = []
    for z in zweige[:12]:
        name = z[len("origin/"):]
        anzahl = git(ordner, "rev-list", "--count", f"{haupt}..{z}") or "?"
        letzter = git(ordner, "log", "-1", "--format=%cI", z)
        prs = pr_stand(besitzer, repo, name)
        if prs is None:
            funde.append((name, anzahl, "PR-Stand unbekannt (gh oder Netz fehlt)"))
        elif not prs:
            funde.append((name, anzahl, "nie als Pull Request angelegt"))
        else:
            pr = prs[0]
            if pr.get("state") == "open":
                funde.append((name, anzahl, f"PR #{pr['number']} offen, nicht gemergt"))
            elif pr.get("merged_at"):
                t_merge, t_letzt = zeit(pr["merged_at"]), zeit(letzter)
                if t_merge and t_letzt and t_letzt > t_merge:
                    funde.append((name, anzahl, f"Nachzügler: Commits nach dem Merge von PR #{pr['number']}"))
            else:
                funde.append((name, anzahl, f"PR #{pr['number']} geschlossen ohne Merge"))
    if len(zweige) > 12:
        funde.append(("…", str(len(zweige) - 12), "weitere Zweige nicht geprüft"))
    return funde


def main():
    ordner = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    funde = pruefen(ordner)
    if not funde:
        return 0
    print("\n## ⚠ Zweig-Alarm: Arbeit, die nicht auf main ist")
    for name, anzahl, stand in funde:
        print(f"- `{name}`: {anzahl} Commits – {stand}")
    print("Projektleiter: Sag Simon das als Erstes in einfachen Worten. Bevor du auf derselben Basis weiterbaust: "
          "klären, ob diese Arbeit dazugehört (übernehmen, als Entwurfs-PR sichern oder bewusst verwerfen). "
          "Zweige ohne PR sofort als Entwurfs-PR anlegen (Grundgesetz „Nichts geht verloren“, wissen/grundgesetz/autonomie.md).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
