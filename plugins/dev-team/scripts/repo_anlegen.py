#!/usr/bin/env python3
"""Neues privates GitHub-Repo unter roelzer anlegen – auch aus Cloud-Sitzungen, ohne Klick von Simon.

Warum: Cloud-Sitzungen dürfen nur mit Repos arbeiten, die schon an der Sitzung hängen; `POST /user/repos` sperrt die
Umgebung. Erlaubt ist aber, im angehängten Plugin-Repo einen Workflow zu starten. Der Workflow
`.github/workflows/repo-anlegen.yml` in roelzer/roelz-plugins legt das Repo mit Simons fein begrenztem Token an
(Geheimnis REPO_ANLEGEN_TOKEN, nur „Administration: write“). Er legt nur an – immer privat, nie etwas Vorhandenes
ändern oder löschen.

Ablauf: Workflow starten, auf den Lauf warten, Ergebnis melden. Danach hängt die Sitzung das neue Repo mit dem
Werkzeug `add_repo` (owner roelzer, access push) an – das kann kein Skript.

  python3 repo_anlegen.py <name> [--beschreibung TEXT] [--warten SEKUNDEN] [--trocken]
Exit 0 = angelegt, 1 = Lauf gescheitert (Grund ausgegeben), 2 = Name ungültig, 3 = Schlüssel fehlt (Nur Simon),
4 = gibt es schon, 5 = Workflow nicht erreichbar (roelz-plugins nicht angehängt, kein gh, kein Netz).
Kosten: keine (ein Actions-Lauf von wenigen Sekunden im öffentlichen Repo).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone

PLUGIN_REPO = "roelzer/roelz-plugins"
WORKFLOW = "repo-anlegen.yml"
BESITZER = "roelzer"
NAME_MUSTER = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9._-]{0,99}$")
ANLEITUNG = "plugins/dev-team/wissen/repo-anlegen.md"


def name_gueltig(name):
    return bool(NAME_MUSTER.fullmatch(name or "")) and not name.lower().endswith(".git")


def gh(*args, eingabe=None):
    """-> (daten, fehlertext)."""
    try:
        r = subprocess.run(["gh", *args], input=eingabe, capture_output=True, text=True, timeout=30,
                           env={**os.environ, "GH_PROMPT_DISABLED": "1", "NO_COLOR": "1"})
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, str(e)
    if r.returncode != 0:
        return None, (r.stderr or r.stdout).strip()
    text = r.stdout.strip()
    if not text:
        return {}, ""
    try:
        return json.loads(text), ""
    except ValueError:
        return text, ""


def lauf_finden(laeufe, name, seit, alte_ids=()):
    """Neuester Lauf für diesen Namen, nach `seit` (ISO-Zeit) gestartet und nicht schon vor dem Start da."""
    titel = f"Repo anlegen: {name}"
    passend = [l for l in laeufe if l.get("display_title") == titel and (l.get("created_at") or "") >= seit
               and l.get("id") not in alte_ids]
    passend.sort(key=lambda l: l.get("created_at") or "", reverse=True)
    return passend[0] if passend else None


def grund_einordnen(meldungen):
    """Fehlermeldungen des Laufs -> (exit-code, satz)."""
    text = " ".join(meldungen)
    if "REPO_ANLEGEN_TOKEN fehlt" in text:
        return 3, "Schlüssel fehlt: Simon muss REPO_ANLEGEN_TOKEN einmal eintragen (" + ANLEITUNG + ")."
    if "gibt es schon" in text or "already exists" in text:
        return 4, "Das Repo gibt es schon – nichts geändert. Einfach mit add_repo anhängen."
    if "Ungültiger Name" in text:
        return 2, "Name ungültig."
    if "Bad credentials" in text or "HTTP 401" in text:
        return 3, "Schlüssel abgelaufen oder falsch: Simon muss REPO_ANLEGEN_TOKEN erneuern (" + ANLEITUNG + ")."
    return 1, "Lauf gescheitert: " + (text[:300] or "ohne Meldung – Lauf auf GitHub ansehen.")


def meldungen_holen(lauf_id):
    jobs, _ = gh("api", f"repos/{PLUGIN_REPO}/actions/runs/{lauf_id}/jobs")
    meldungen = []
    for job in (jobs or {}).get("jobs", []) if isinstance(jobs, dict) else []:
        notizen, _ = gh("api", f"repos/{PLUGIN_REPO}/check-runs/{job.get('id')}/annotations")
        for n in notizen if isinstance(notizen, list) else []:
            meldungen.append(n.get("message", ""))
    return meldungen


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("name")
    p.add_argument("--beschreibung", default="")
    p.add_argument("--warten", type=int, default=180)
    p.add_argument("--trocken", action="store_true", help="nur prüfen, nichts starten")
    a = p.parse_args(argv)

    if not name_gueltig(a.name):
        print(f"Name ungültig: {a.name!r} – nur Buchstaben, Ziffern, Punkt, Bindestrich, Unterstrich, höchstens 100 Zeichen.")
        return 2
    if len(a.beschreibung) > 350:
        print("Beschreibung zu lang (höchstens 350 Zeichen).")
        return 2
    if a.trocken:
        print(f"Trocken: würde {BESITZER}/{a.name} (privat) über {PLUGIN_REPO}/{WORKFLOW} anlegen.")
        return 0

    # 30 s Spielraum für Uhrabweichung zwischen Sitzung und GitHub
    seit = datetime.fromtimestamp(time.time() - 30, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    laeufe_url = f"repos/{PLUGIN_REPO}/actions/workflows/{WORKFLOW}/runs?event=workflow_dispatch&per_page=20"

    def laeufe():
        daten, _ = gh("api", laeufe_url)
        return (daten or {}).get("workflow_runs", []) if isinstance(daten, dict) else []

    alte_ids = {l.get("id") for l in laeufe()}
    _, fehler = gh("api", "-X", "POST", f"repos/{PLUGIN_REPO}/actions/workflows/{WORKFLOW}/dispatches",
                   "-f", "ref=main", "-f", f"inputs[name]={a.name}", "-f", f"inputs[beschreibung]={a.beschreibung}")
    if fehler:
        print(f"Workflow nicht erreichbar: {fehler[:300]}")
        print(f"Tipp: {PLUGIN_REPO} mit add_repo (access push) an die Sitzung hängen und erneut versuchen.")
        return 5

    ende = time.time() + a.warten
    lauf = None
    while time.time() < ende:
        time.sleep(5)
        lauf = lauf_finden(laeufe(), a.name, seit, alte_ids)
        if lauf and lauf.get("status") == "completed":
            break
    if not lauf or lauf.get("status") != "completed":
        print(f"Lauf nach {a.warten} s nicht fertig – das Repo kann trotzdem noch entstehen. Später add_repo versuchen "
              f"oder unter https://github.com/{PLUGIN_REPO}/actions nachsehen; nicht erneut starten.")
        return 1
    if lauf.get("conclusion") == "success":
        print(f"Angelegt: {BESITZER}/{a.name} (privat). Jetzt mit add_repo (owner {BESITZER}, repo {a.name}, access push) anhängen.")
        return 0
    code, satz = grund_einordnen(meldungen_holen(lauf.get("id")))
    print(satz)
    print(f"Lauf: {lauf.get('html_url', '')}")
    return code


if __name__ == "__main__":
    sys.exit(main())
