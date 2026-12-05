#!/usr/bin/env python3
"""PreToolUse-Hook (Bash/PowerShell): die eine Veröffentlichen-Sperre des Dev-Teams (seit 3.58).

Vorher gab es vier: die Deploy-Sperre des Dev-Teams (nur mit grüner Schranke) und je eine im Website-, CI- und
Spiele-Bauer (nur nach Simons Ja). Jetzt gilt überall dieselbe Bedingung:

    Veröffentlichen ohne Rückfrage nur, wenn (1) die Prüfung für genau diesen Stand grün ist
    und (2) Simons Satz vorliegt, der das Veröffentlichen verlangt.

- Prüfung nicht grün → gesperrt (bei echten Deploy-Befehlen). Bei `git push`, `rsync`, `scp` in einem Fach-Ordner
  fragt Claude Code Simon, denn das kann auch ein normaler Code-Push sein.
- Prüfung grün, aber kein Satz → Fach-Ordner: Claude Code fragt Simon (seine Antwort ist der Satz).
  Dev-Team-Projekt: keine Entscheidung, die Rechte entscheiden (Simons Autonom-Vorlage erlaubt eigene Deploys,
  Simon, 01.12.2026: „muss ich immer noch dreimal bestätigen“).
- Prüfung grün und Satz → erlaubt.

Was „Prüfung“ und „Satz“ je Ort heißen:
| Ort | Prüfung grün | Simons Satz |
|---|---|---|
| Dev-Team-Projekt (`.claude/dev-team.json`) | `.dev-team/schranke-ok/<commit>` und nichts Ungespeichertes | `.dev-team/veroeffentlichen.md` |
| `website/<name>/` | `arbeit/pruefung/pruefung.json` ohne P0, neuer als `site/` | `arbeit/veroeffentlichen.md` |
| `spiele/<name>/` | `arbeit/pruefung.json` ohne FEHLER, neuer als das Spiel, `arbeit/` nicht im Upload | `arbeit/veroeffentlichen.md` |
| `ci/<name>/` | `arbeit/pruefung/paket.json` mit ok, neuer als `marke/` | `arbeit/veroeffentlichen.md` |
Der Satz ist eine Zeile `Simon: „…“` mit Simons wörtlichem Auftrag (Simon, 24.11.2026: „angenommen es steht im Auftrag,
dann soll das auch gleich erstellt und gepusht werden“).

Ausgabe: gesperrt → Begründung auf stderr, Exit 2. Rückfrage/erlaubt → JSON mit permissionDecision. Sonst nichts.
Ehrlich: Eine Befehls-Sperre fängt bekannte Befehle, keine Umwege über eigene Programme.
"""
import json
import os
import re
import subprocess
import sys

# Echte Veröffentlichung in Dev-Team-Projekten (versions upload ist nur eine Vorschau, siehe wissen/vorschau.md).
DEPLOY = re.compile(
    r"\bwrangler(\.cmd)?\s+(pages\s+deploy|versions\s+deploy|deploy)\b"
    r"|\bvercel\b[^\n;&|]*\s--prod\b"
    r"|\bnetlify\s+deploy\b[^\n;&|]*\s--prod\b"
    r"|\bfirebase\s+deploy\b",
    re.I,
)
# In Fach-Ordnern (Website, Spiel, CI) zählt mehr als Veröffentlichen: jede Vorschau-Adresse und jeder Upload-Weg.
FACH_DEPLOY = re.compile(
    r"\bveroeffentlichen\.mjs\b"
    r"|\bwrangler\S*\b[^|;&\n]*\b(deploy|publish|versions\s+(upload|deploy)|pages\s+project\s+upload)\b"
    r"|\b(npm|pnpm|yarn|bun)\s+(run\s+)?(deploy|publish)\b|\bgh-pages\b|\bnetlify\s+deploy|\bvercel\b"
    r"|\bfirebase\s+deploy|\bsurge\b|\bbutler\s+push\b",
    re.I,
)
FACH_UMWEG = re.compile(r"\bgit\s+push\b|\b(rsync|scp|sftp|lftp)\b", re.I)
SATZ = re.compile(r"^\s*[-*]?\s*Simon\s*:\s*\S", re.I | re.M)
SHELL = re.compile(r"\|\s*(sudo\s+)?(ba|z|da)?sh\b|\b(ba|z|da)?sh\s+(-s\s*)?<<|\|\s*(python3?|node)\b")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")


def ohne_heredoc_text(befehl):
    """Text in einem Heredoc ist Dateiinhalt (z. B. QUELLEN.md mit „git push“ als Pflegehinweis), kein Befehl –
    außer der Heredoc geht an eine Shell oder ein Programm."""
    raus, ende = [], None
    for z in (befehl or "").split("\n"):
        if ende is not None:
            if z.lstrip("\t") == ende:
                ende = None
                raus.append(z)
            continue
        raus.append(z)
        m = HEREDOC.search(z)
        if m and not SHELL.search(z):
            ende = m.group(2)
    return "\n".join(raus)


def befehl_aus_eingabe(daten):
    ti = daten.get("tool_input") or {}
    return ti.get("command") or ""


def projektordner(daten):
    return daten.get("cwd") or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def git(ordner, *args):
    try:
        return subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return None


def wurzel(ordner):
    r = git(ordner, "rev-parse", "--show-toplevel")
    return r.stdout.strip() if r and r.returncode == 0 else None


def hat_satz(datei):
    try:
        return bool(SATZ.search(open(datei, encoding="utf-8", errors="replace").read()))
    except OSError:
        return False


def juengste(ordner, ohne=("node_modules",), ohne_dateien=()):
    t = 0.0
    for dp, dns, fns in os.walk(ordner):
        dns[:] = [d for d in dns if d not in ohne]
        for n in fns:
            if n in ohne_dateien:
                continue
            try:
                t = max(t, os.path.getmtime(os.path.join(dp, n)))
            except OSError:
                pass
    return t


def befunde(datei, schwere):
    try:
        return len([b for b in json.load(open(datei, encoding="utf-8")).get("befunde") or [] if b.get("schwere") == schwere])
    except (OSError, ValueError, AttributeError):
        return 1


# --- Dev-Team-Projekt ---------------------------------------------------------------------------------------------

def schranke_gruen(w):
    """None = grün, sonst der Grund."""
    kopf = git(w, "rev-parse", "HEAD")
    if not kopf or kopf.returncode != 0:
        return "Kein Git-Commit gefunden – erst committen und die Schranke laufen lassen."
    commit = kopf.stdout.strip()
    status = git(w, "status", "--porcelain", "--untracked-files=no")
    offen = [z for z in (status.stdout.splitlines() if status else []) if ".dev-team/" not in z]
    if offen:
        return ("Im Arbeitsordner liegen ungespeicherte Änderungen (%d Dateien). Erst committen, dann Schranke, dann "
                "veröffentlichen – sonst geht ungeprüfter Stand online." % len(offen))
    if not os.path.isfile(os.path.join(w, ".dev-team", "schranke-ok", commit)):
        return ("Für Commit %s gibt es keinen Nachweis der grünen Test-Schranke (.dev-team/schranke-ok/%s). "
                "Erst die Schranke laufen lassen (scripts/pruefe-tests.sh), dann erneut veröffentlichen." % (commit[:8], commit))
    return None


def pruefen(befehl, ordner):
    """Dev-Team-Teil (wie bis 3.54): None, wenn kein Einwand, sonst der Sperrgrund."""
    if not DEPLOY.search(ohne_heredoc_text(befehl)):
        return None
    w = wurzel(ordner) or ordner
    if not os.path.isfile(os.path.join(w, ".claude", "dev-team.json")):
        return None
    return schranke_gruen(w)


def dev_team(befehl, ordner):
    if not DEPLOY.search(befehl):
        return None
    w = wurzel(ordner) or ordner
    if not os.path.isfile(os.path.join(w, ".claude", "dev-team.json")):
        return None
    grund = schranke_gruen(w)
    if grund:
        return ("deny", grund)
    if hat_satz(os.path.join(w, ".dev-team", "veroeffentlichen.md")):
        return ("allow", "Schranke grün für diesen Commit, Simons Satz in .dev-team/veroeffentlichen.md.")
    return None


# --- Fach-Ordner (website/, spiele/, ci/) -------------------------------------------------------------------------

def nach_oben(ordner, test, tiefe=10):
    d = os.path.abspath(ordner)
    for _ in range(tiefe):
        if test(d):
            return d
        oben = os.path.dirname(d)
        if oben == d:
            break
        d = oben
    return None


def unterordner(d):
    try:
        return sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n)))
    except OSError:
        return []


def website_pruefung(w, n):
    arbeit = os.path.join(w, "website", n, "arbeit")
    pj = os.path.join(arbeit, "pruefung", "pruefung.json")
    if not os.path.isfile(pj):
        return "es gibt noch keine Prüfung (pruefen.mjs)"
    p0 = befunde(pj, "P0")
    if p0:
        return "die Prüfung hat %d P0" % p0
    if os.path.getmtime(pj) < juengste(os.path.join(w, "website", n, "site")):
        return "die Seite wurde nach der letzten Prüfung geändert"
    return None


def arbeit_wird_mitveroeffentlicht(w, n):
    """Probearbeit 24.11.2026: Zeigt wrangler.jsonc auf spiele/<name>, ginge arbeit/ (Fotos, Prüfberichte) mit online."""
    spiel = os.path.join(w, "spiele", n)
    for datei in (os.path.join(w, "wrangler.jsonc"), os.path.join(w, "wrangler.json"),
                  os.path.join(spiel, "wrangler.jsonc"), os.path.join(spiel, "wrangler.json")):
        try:
            m = re.search(r'"directory"\s*:\s*"([^"]+)"', open(datei, encoding="utf-8").read())
        except OSError:
            continue
        if not m:
            continue
        ziel = os.path.normpath(os.path.join(os.path.dirname(datei), m.group(1)))
        rel = os.path.relpath(os.path.join(spiel, "arbeit"), ziel)
        if rel.startswith("..") or os.path.isabs(rel):
            continue
        muster = rel.replace(os.sep, "/")
        try:
            ignor = open(os.path.join(ziel, ".assetsignore"), encoding="utf-8").read()
        except OSError:
            ignor = ""
        if not any(z.strip().strip("/") in ("arbeit", muster, "**/arbeit") for z in ignor.splitlines()):
            return ("der Upload-Ordner %s enthält %s/ (Fotos, Prüfberichte) – erst eine .assetsignore mit der Zeile „%s“ "
                    "in den Upload-Ordner legen" % (os.path.relpath(ziel, w), os.path.relpath(os.path.join(spiel, "arbeit"), w), muster))
    return None


def spiel_pruefung(w, n):
    arbeit = os.path.join(w, "spiele", n, "arbeit")
    pj = os.path.join(arbeit, "pruefung.json")
    if not os.path.isfile(pj):
        return "spielpruefen.mjs ist noch nicht gelaufen"
    fehler = befunde(pj, "FEHLER")
    if fehler:
        return "die Prüfung hat %d FEHLER" % fehler
    if os.path.getmtime(pj) < juengste(os.path.join(w, "spiele", n), ("node_modules", "arbeit"), (".assetsignore",)):
        return "das Spiel wurde nach der letzten Prüfung geändert"
    return arbeit_wird_mitveroeffentlicht(w, n)


def ci_pruefung(w, n):
    marke = os.path.join(w, "ci", n, "marke")
    pj = os.path.join(w, "ci", n, "arbeit", "pruefung", "paket.json")
    if not os.path.isdir(marke):
        return "es gibt noch kein Markenpaket (marke/)"
    if not os.path.isfile(pj):
        return "das Paket ist nicht geprüft (logo_pruefen.py --paket)"
    try:
        ok = json.load(open(pj, encoding="utf-8")).get("ok") is True
    except (OSError, ValueError, AttributeError):
        ok = False
    if not ok:
        return "die Paketprüfung ist nicht grün"
    if os.path.getmtime(pj) + 1 < juengste(marke):
        return "marke/ wurde nach der letzten Prüfung geändert"
    return None


def ist_ci_wurzel(d):
    # Ein bloßer Ordner ci/ (CI-Skripte eines Entwicklungsprojekts) zählt nicht.
    ci = os.path.join(d, "ci")
    return any(os.path.isdir(os.path.join(ci, n, "arbeit")) or os.path.isdir(os.path.join(ci, n, "marke"))
               for n in unterordner(ci))


FAECHER = (
    # (Name, Ordner, Wurzel-Test, Erwähnung im Befehl, Prüfung, Skill)
    ("Website", "website", lambda d: os.path.isdir(os.path.join(d, "website")), re.compile(r"website/"), website_pruefung, "dev-team:website"),
    ("Spiel", "spiele", lambda d: os.path.isdir(os.path.join(d, "spiele")), re.compile(r"spiele/"), spiel_pruefung, "dev-team:spiel"),
    ("CI", "ci", ist_ci_wurzel, re.compile(r"\bci/[^/\s]+/(arbeit|marke)\b"), ci_pruefung, "dev-team:ci"),
)


def fach(befehl, ordner):
    echt = FACH_DEPLOY.search(befehl)
    if not echt and not FACH_UMWEG.search(befehl):
        return None
    urteile = []
    for name, sub, ist_wurzel, erwaehnt, pruefung, skill in FAECHER:
        w = nach_oben(ordner, ist_wurzel)
        if not w and not erwaehnt.search(befehl):
            continue
        projekte = [n for n in unterordner(os.path.join(w, sub))] if w else []
        mit_satz = [n for n in projekte if hat_satz(os.path.join(w, sub, n, "arbeit", "veroeffentlichen.md"))]
        frage = ("Simon, willst du das jetzt wirklich online stellen? (Verlangt es der Auftrag: Simons Satz als Zeile "
                 "„Simon: …“ nach %s/<name>/arbeit/veroeffentlichen.md, Prüfung laufen lassen, dann erneut – Skill %s.)" % (sub, skill))
        if mit_satz:
            gruende = []
            for n in mit_satz:
                g = pruefung(w, n)
                if not g:
                    urteile.append(("allow", "Veröffentlichen laut Auftrag (%s/%s/arbeit/veroeffentlichen.md), Prüfung grün." % (sub, n)))
                    break
                gruende.append("%s/%s: %s" % (sub, n, g))
            else:
                g = "Der Auftrag sagt veröffentlichen, aber " + "; ".join(gruende) + ". Erst prüfen, dann veröffentlichen."
                urteile.append(("deny", g) if echt else ("ask", g + " " + frage))
            continue
        gruen = [n for n in projekte if not pruefung(w, n)]
        if echt and projekte and not gruen:
            g = "; ".join("%s/%s: %s" % (sub, n, pruefung(w, n)) for n in projekte[:3])
            urteile.append(("deny", "Ungeprüfter Stand geht nicht online (%s). Erst die Prüfung grün, dann mit Simons Satz "
                                    "veröffentlichen (Skill %s)." % (g, skill)))
        else:
            urteile.append(("ask", "%s: Veröffentlichen nur mit grüner Prüfung und Simons Satz. %s" % (name, frage)))
    return zusammen(urteile)


def zusammen(urteile):
    for art in ("deny", "ask", "allow"):
        for u in urteile:
            if u and u[0] == art:
                return u
    return None


def entscheiden(daten):
    """Gesamturteil: (art, grund) oder None. Strengstes Urteil gewinnt (deny > ask > allow)."""
    if daten.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    befehl = ohne_heredoc_text(befehl_aus_eingabe(daten))
    ordner = projektordner(daten)
    return zusammen([dev_team(befehl, ordner), fach(befehl, ordner)])


def main():
    try:
        daten = json.load(sys.stdin)
    except ValueError:
        return 0
    u = entscheiden(daten)
    if not u:
        return 0
    art, grund = u
    if art == "deny":
        sys.stderr.write("Veröffentlichen-Sperre (Dev-Team): " + grund + "\n")
        return 2
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": art,
                                             "permissionDecisionReason": "Veröffentlichen-Sperre: " + grund}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
