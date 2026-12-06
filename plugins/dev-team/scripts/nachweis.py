#!/usr/bin/env python3
"""Prüfnachweis von GitHub: grüner Prüflauf auf genau dem Commit (seit 3.59, Gegenprobe S12).

Warum: Der lokale Nachweis der Test-Schranke (`.dev-team/schranke-ok/<commit>`) ist eine einfache Datei. Wer im
Projektordner schreiben darf (der Projektleiter), kann ihn fälschen. Einen Check-Lauf („check run“) auf GitHub kann
dagegen nur eine GitHub-App anlegen, also der Prüflauf selbst (GitHub Actions) – mit dem Zugang einer Sitzung
(`gh`, persönlicher Schlüssel) geht das nicht. Darum zählt bei Projekten mit GitHub-Repo nur dieser Nachweis:

  - es gibt mindestens einen Check-Lauf von GitHub Actions auf dem Commit,
  - alle sind fertig, keiner ist rot (failure, cancelled, timed_out, action_required, startup_failure, stale),
  - liegt der Dev-Team-Prüflauf im Projekt (`.github/workflows/dev-team.yml`, Vorlage `vorlagen/ci-github.yml`),
    muss sein Lauf `schranken` dabei und grün sein.

Ohne GitHub-Repo (nur lokal, andere Plattform) gibt es diesen Nachweis nicht; dann bleibt die lokale Datei die
einzige Vorprüfung, und die Lücke S12 bleibt dort offen (docs/GEGENPROBE.md).

  python3 nachweis.py [ordner] [commit]   # Ausgabe: Grund oder „grün“, Exit 0 = grün, 1 = nicht grün, 2 = kein GitHub

Ehrlich: Der Aufruf geht über `gh` aus dem Suchpfad der Sitzung. Wer einen eigenen `gh` vorne in den Suchpfad legen
kann, kann auch diese Abfrage fälschen – das ist schwerer als eine Datei anlegen, aber nicht unmöglich. Den letzten
Riegel bildet der Zweigschutz auf GitHub (Pflicht-Check „schranken“), den scripts/zweigschutz.py beim Anlegen bzw.
Aufnehmen des Projekts einrichtet (oder Simon nach Anleitung, wenn die Rechte fehlen).
"""
import json
import os
import re
import subprocess
import sys

WORKFLOW = ".github/workflows/dev-team.yml"
PFLICHT_LAUF = "schranken"
ROT = {"failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale"}
GITHUB_URL = re.compile(r"github\.com[:/]+([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$", re.I)


def _git(ordner, *args):
    try:
        r = subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=15,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def github_repo(ordner):
    """(besitzer, repo) aus dem Remote origin, wenn es auf GitHub liegt; sonst None. Cloud-Sitzungen haben oft einen
    lokalen Proxy als origin (…/git/<besitzer>/<repo>) – der zählt auch, wenn der Pfad so aussieht."""
    url = _git(ordner, "remote", "get-url", "origin") or ""
    m = GITHUB_URL.search(url)
    if m:
        return m.group(1), m.group(2)
    m = re.search(r"^https?://(?:127\.0\.0\.1|localhost)(?::\d+)?/git/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$", url)
    if m:
        return m.group(1), m.group(2)
    return None


def gh_json(ordner, *args):
    """gh aufrufen und JSON lesen. Rückgabe: (daten, fehlertext)."""
    try:
        r = subprocess.run(["gh", *args], cwd=ordner, capture_output=True, text=True, timeout=12,
                           env={**os.environ, "GH_PROMPT_DISABLED": "1", "NO_COLOR": "1"})
    except FileNotFoundError:
        return None, "das GitHub-Werkzeug gh fehlt"
    except (OSError, subprocess.SubprocessError) as e:
        return None, "gh antwortet nicht (%s)" % e.__class__.__name__
    if r.returncode != 0:
        zeile = ((r.stderr or r.stdout or "").strip().splitlines() or ["ohne Meldung"])[0][:160]
        return None, "gh meldet einen Fehler: %s" % zeile
    try:
        return json.loads(r.stdout or "null"), None
    except ValueError:
        return None, "gh liefert kein JSON"


def workflow_im_stand(ordner, commit):
    if _git(ordner, "cat-file", "-e", "%s:%s" % (commit, WORKFLOW)) is not None:
        return True
    return os.path.isfile(os.path.join(ordner, WORKFLOW))


def check_gruen(ordner, commit, repo=None):
    """None = grün. Sonst der Grund (Text). Ohne GitHub-Repo: Grund beginnt mit „kein GitHub“."""
    repo = repo or github_repo(ordner)
    if not repo:
        return "kein GitHub-Repo"
    besitzer, name = repo
    daten, fehler = gh_json(ordner, "api", "repos/%s/%s/commits/%s/check-runs?per_page=100" % (besitzer, name, commit))
    kurz = commit[:8]
    if fehler:
        return ("Der Prüfnachweis von GitHub für %s ist nicht abrufbar: %s. Ohne ihn geht nichts nach main oder "
                "online (Nachweis, den kein Agent schreiben kann)." % (kurz, fehler))
    laeufe = [c for c in (daten or {}).get("check_runs") or [] if isinstance(c, dict)]
    actions = [c for c in laeufe if ((c.get("app") or {}).get("slug") or "") == "github-actions"]
    if not actions:
        hilfe = ("Der Dev-Team-Prüflauf fehlt im Projekt: Vorlage vorlagen/ci-github.yml nach %s legen, committen, "
                 "pushen." % WORKFLOW) if not workflow_im_stand(ordner, commit) else "Erst pushen, dann warten, bis der Prüflauf fertig ist."
        return "Auf GitHub gibt es für Commit %s keinen Prüflauf (GitHub Actions). %s" % (kurz, hilfe)
    offen = [c.get("name") or "?" for c in actions if c.get("status") != "completed"]
    rot = [c.get("name") or "?" for c in actions if c.get("status") == "completed" and c.get("conclusion") in ROT]
    if rot:
        return "Der Prüflauf auf GitHub ist rot für %s (%s). Erst beheben, dann erneut." % (kurz, ", ".join(rot[:4]))
    if offen:
        return ("Der Prüflauf auf GitHub läuft noch für %s (%s). Warten (gh pr checks --watch), dann erneut."
                % (kurz, ", ".join(offen[:4])))
    if workflow_im_stand(ordner, commit):
        pflicht = [c for c in actions if (c.get("name") or "") == PFLICHT_LAUF]
        if not pflicht or any(c.get("conclusion") != "success" for c in pflicht):
            return ("Der Dev-Team-Prüflauf (%s, Lauf „%s“) hat für %s kein grünes Ergebnis."
                    % (WORKFLOW, PFLICHT_LAUF, kurz))
    if not any(c.get("conclusion") == "success" for c in actions):
        return "Auf GitHub ist für %s kein Prüflauf grün (nur übersprungen/neutral)." % kurz
    return None


def pr_kopf(ordner, nummer=None, repo=None):
    """(kopf_sha, basiszweig) eines Pull Requests oder (None, fehler)."""
    if repo and nummer and str(nummer).isdigit():
        daten, fehler = gh_json(ordner, "api", "repos/%s/%s/pulls/%s" % (repo[0], repo[1], nummer))
        if fehler:
            return None, fehler
        return ((daten or {}).get("head") or {}).get("sha"), ((daten or {}).get("base") or {}).get("ref")
    args = ["pr", "view"] + ([str(nummer)] if nummer else []) + ["--json", "headRefOid,baseRefName"]
    daten, fehler = gh_json(ordner, *args)
    if fehler:
        return None, fehler
    return (daten or {}).get("headRefOid"), (daten or {}).get("baseRefName")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ordner = args[0] if args else os.getcwd()
    commit = args[1] if len(args) > 1 else (_git(ordner, "rev-parse", "HEAD") or "")
    if not github_repo(ordner):
        print("kein GitHub-Repo: es gibt keinen Prüfnachweis von außen, nur die lokale Schranke (Lücke S12 bleibt).")
        return 2
    grund = check_gruen(ordner, commit)
    print(grund or "grün: Prüflauf auf GitHub für %s bestanden." % commit[:8])
    return 1 if grund else 0


if __name__ == "__main__":
    sys.exit(main())
