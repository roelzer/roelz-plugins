#!/usr/bin/env python3
"""Zweigschutz für den Hauptzweig eines Projekts auf GitHub einrichten (Regelsatz, Gegenprobe M20).

Warum: Ein Hook sieht nur den Befehlstext. `x=main; git push origin HEAD:$x` kommt an ihm vorbei (M20). Die letzte
Linie ist ein Regelsatz auf GitHub. Im Plugin-Repo gibt es ihn seit 06.12.2026; in den Projekten, die das Dev-Team
baut, richtet dieses Skript ihn beim Anlegen bzw. Aufnehmen ein (neues-projekt, projekt-aufnehmen, online-stellen).

Der Regelsatz „Dev-Team: Hauptzweig schützen“ gilt für den Standardzweig:
  - Änderungen nur per Pull Request, 0 Pflicht-Freigaben (Simon arbeitet allein; der Projektleiter führt zusammen),
  - Pflicht-Check „schranken“ (Dev-Team-Prüflauf .github/workflows/dev-team.yml), sobald der Prüflauf im Projekt
    liegt – vorher würde ein Pflicht-Check, den es nie gibt, jeden Merge sperren; ein späterer Aufruf ergänzt ihn,
  - kein Force-Push, kein Löschen, keine Ausnahmen.
Gibt es den Regelsatz schon, ergänzt das Skript nur fehlende Regeln (nie entfernen, nie lockern).

Geht es nicht (keine Admin-Rechte, privates Repo im Gratis-Konto – dort gibt es Regelsätze nicht, gh fehlt, kein
Netz), scheitert nichts: Das Skript meldet den Grund und gibt eine Anleitung mit Link für Simon aus; mit
--eintragen landet sie als Haken unter „Nur Simon“ in docs/OFFENE_FRAGEN.md.

  python3 zweigschutz.py [projektordner] [--eintragen] [--check NAME ...] [--trocken]
Exit 0 = eingerichtet oder schon da, 1 = nicht möglich (Anleitung ausgegeben), 2 = kein GitHub-Repo.
Kosten: keine (ein API-Aufruf mit Simons gh-Anmeldung).
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nachweis  # noqa: E402

NAME = "Dev-Team: Hauptzweig schützen"
PFLICHT_CHECK = nachweis.PFLICHT_LAUF  # „schranken“


def gh(ordner, *args, eingabe=None):
    """-> (daten, fehlertext). Fehlertext enthält die Meldung von GitHub (für die Einordnung)."""
    try:
        r = subprocess.run(["gh", *args], cwd=ordner, input=eingabe, capture_output=True, text=True, timeout=20,
                           env={**os.environ, "GH_PROMPT_DISABLED": "1", "NO_COLOR": "1"})
    except FileNotFoundError:
        return None, "das GitHub-Werkzeug gh fehlt"
    except (OSError, subprocess.SubprocessError) as e:
        return None, "gh antwortet nicht (%s)" % e.__class__.__name__
    if r.returncode != 0:
        return None, " ".join(((r.stderr or "") + " " + (r.stdout or "")).split())[:400] or "gh meldet einen Fehler"
    try:
        return json.loads(r.stdout or "null"), None
    except ValueError:
        return None, "gh liefert kein JSON"


def regeln(mit_check, checks):
    r = [
        {"type": "deletion"},
        {"type": "non_fast_forward"},
        {"type": "pull_request", "parameters": {
            "required_approving_review_count": 0, "dismiss_stale_reviews_on_push": False,
            "require_code_owner_review": False, "require_last_push_approval": False,
            "required_review_thread_resolution": False}},
    ]
    if mit_check and checks:
        r.append({"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": False,
            "required_status_checks": [{"context": c} for c in checks]}})
    return r


def regelsatz(mit_check, checks):
    return {"name": NAME, "target": "branch", "enforcement": "active", "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
            "rules": regeln(mit_check, checks)}


def ergaenzen(alt, neu):
    """Fehlende Regeln aus neu in alt ergänzen; vorhandene bleiben unverändert. -> (regeln, ergänzt?)"""
    vorhanden = {r.get("type") for r in alt if isinstance(r, dict)}
    dazu = [r for r in neu if r["type"] not in vorhanden]
    return list(alt) + dazu, bool(dazu)


def einordnen(fehler):
    """GitHub-Meldung -> verständlicher Grund."""
    f = (fehler or "").lower()
    if "upgrade to github pro" in f or "make this repository public" in f:
        return ("Das Repo ist privat und das GitHub-Konto ist kostenlos – Regelsätze gibt es dort nur für öffentliche "
                "Repos oder mit GitHub Pro. Nichts kaufen ohne Simon; der Schutz bleibt dann bei den Sperren des "
                "Dev-Teams.")
    if "http 403" in f or "http 404" in f or "must have admin" in f or "resource not accessible" in f:
        return "Der GitHub-Zugang dieser Sitzung darf die Repo-Einstellungen nicht ändern (Admin-Rechte fehlen)."
    if "gh fehlt" in f or "antwortet nicht" in f or "auth" in f or "could not resolve" in f:
        return "GitHub ist von hier nicht erreichbar oder gh ist nicht angemeldet (%s)." % fehler[:120]
    return "GitHub hat abgelehnt: %s" % fehler[:200]


def anleitung(besitzer, repo, checks, mit_check):
    check = (" 4. „Require status checks to pass“ → „Add checks“ → `%s` wählen." % ", ".join(checks)) if mit_check and checks else ""
    return ("Zweigschutz für `main` von %s/%s einschalten (1 Minute) – so geht es: 1. https://github.com/%s/%s/settings/rules/new?target=branch "
            "öffnen. 2. Name „%s“, Enforcement „Active“, Target branches → „Add target“ → „Include default branch“. "
            "3. Haken bei „Restrict deletions“, „Block force pushes“ und „Require a pull request before merging“ "
            "(Required approvals: 0).%s 5. „Create“. (Privates Repo im Gratis-Konto: geht nur mit GitHub Pro oder als "
            "öffentliches Repo – dann diesen Punkt einfach abhaken.)"
            % (besitzer, repo, besitzer, repo, NAME, check))


def eintragen(projekt, text):
    """Haken unter „## Nur Simon“ in docs/OFFENE_FRAGEN.md (nur einmal)."""
    pfad = os.path.join(projekt, "docs", "OFFENE_FRAGEN.md")
    try:
        alt = open(pfad, encoding="utf-8").read() if os.path.isfile(pfad) else "# Offene Fragen\n"
    except (OSError, UnicodeDecodeError):
        return False
    if "Zweigschutz für `main`" in alt:
        return True
    zeile = "- [ ] " + text + "\n"
    if "## Nur Simon" in alt:
        kopf, rest = alt.split("## Nur Simon", 1)
        teile = rest.split("\n## ", 1)
        block = teile[0].rstrip("\n") + "\n" + zeile
        neu = kopf + "## Nur Simon" + block + ("\n## " + teile[1] if len(teile) > 1 else "")
    else:
        neu = alt.rstrip("\n") + "\n\n## Nur Simon\nWas nur ein Mensch tun kann. Hält den Lauf nie an. Erledigt: `- [x]`.\n\n" + zeile
    try:
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(neu)
    except OSError:
        return False
    return True


def einrichten(projekt, checks=None, trocken=False, mit_eintrag=False):
    """-> (exit_code, text)"""
    repo = nachweis.github_repo(projekt)
    if not repo:
        return 2, "Kein GitHub-Repo (origin) – Zweigschutz entfällt. Liegt das Projekt später auf GitHub, erneut aufrufen."
    besitzer, name = repo
    mit_check = os.path.isfile(os.path.join(projekt, nachweis.WORKFLOW)) or bool(checks)
    checks = list(checks or [PFLICHT_CHECK])
    neu = regelsatz(mit_check, checks)
    if trocken:
        return 0, json.dumps(neu, ensure_ascii=False, indent=2)

    def nicht_moeglich(fehler):
        grund = einordnen(fehler)
        text = anleitung(besitzer, name, checks, mit_check)
        eingetragen = mit_eintrag and eintragen(projekt, text)
        return 1, ("Zweigschutz NICHT eingerichtet: %s\nFür Simon%s: %s"
                   % (grund, " (steht unter „Nur Simon“ in docs/OFFENE_FRAGEN.md)" if eingetragen else "", text))

    liste, fehler = gh(projekt, "api", "repos/%s/%s/rulesets" % (besitzer, name))
    if fehler:
        return nicht_moeglich(fehler)
    vorhanden = next((r for r in (liste or []) if isinstance(r, dict) and r.get("name") == NAME), None)
    if vorhanden and vorhanden.get("id"):
        alt, fehler = gh(projekt, "api", "repos/%s/%s/rulesets/%s" % (besitzer, name, vorhanden["id"]))
        if fehler:
            return nicht_moeglich(fehler)
        zusammen, ergaenzt = ergaenzen((alt or {}).get("rules") or [], neu["rules"])
        if not ergaenzt and (alt or {}).get("enforcement") == "active":
            return 0, "Zweigschutz ist schon eingerichtet (Regelsatz „%s“)." % NAME
        neu_alt = dict(alt or {})
        daten = {"name": NAME, "target": neu_alt.get("target", "branch"), "enforcement": "active",
                 "bypass_actors": neu_alt.get("bypass_actors") or [],
                 "conditions": neu_alt.get("conditions") or neu["conditions"], "rules": zusammen}
        _, fehler = gh(projekt, "api", "-X", "PUT", "repos/%s/%s/rulesets/%s" % (besitzer, name, vorhanden["id"]),
                       "--input", "-", eingabe=json.dumps(daten))
        if fehler:
            return nicht_moeglich(fehler)
        return 0, "Zweigschutz ergänzt (Regelsatz „%s“: fehlende Regeln dazu, nichts gelockert)." % NAME
    _, fehler = gh(projekt, "api", "-X", "POST", "repos/%s/%s/rulesets" % (besitzer, name), "--input", "-",
                   eingabe=json.dumps(neu))
    if fehler:
        return nicht_moeglich(fehler)
    teile = "Pull Request Pflicht (0 Freigaben), kein Force-Push, kein Löschen"
    if mit_check:
        teile += ", Pflicht-Check „%s“" % ", ".join(checks)
    else:
        teile += "; Pflicht-Check fehlt noch (kein %s im Projekt) – nach dem Anlegen des Prüflaufs erneut aufrufen" % nachweis.WORKFLOW
    return 0, "Zweigschutz eingerichtet für %s/%s (Regelsatz „%s“): %s." % (besitzer, name, NAME, teile)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("ordner", nargs="?", default=os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    p.add_argument("--check", action="append", default=[], help="Pflicht-Check (Standard: schranken)")
    p.add_argument("--eintragen", action="store_true", help="bei Fehlschlag Anleitung unter „Nur Simon“ eintragen")
    p.add_argument("--trocken", action="store_true", help="nur den Regelsatz zeigen, nichts senden")
    a = p.parse_args(argv)
    code, text = einrichten(os.path.abspath(a.ordner), a.check, a.trocken, a.eintragen)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
