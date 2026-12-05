#!/usr/bin/env python3
"""Ziel-Prüfung: Ist ein Auftrag wirklich fertig? Erst dann darf der Projektleiter aufhören.

Simon, 02.12.2026: „Nichts darf untergehen und nie auf main landen, dann kann ich's mir auch sparen. Wenn ich einen
Auftrag gebe, will ich, dass erst aufgehört wird, wenn dieses Ziel erfüllt ist.“ – „Ich will auch, dass alle Agenten lernen.“

Ziel erfüllt heißt (jeder Punkt prüfbar, ohne KI):
1. nichts Ungespeichertes im Arbeitsordner (außer .dev-team/),
2. der aktuelle Zweig ist gepusht,
3. alles ist auf main – oder der Merge ist eine Auslieferung, die nur Simon freigeben kann, und steht mit dem Zweig
   unter „Nur Simon“ in docs/OFFENE_FRAGEN.md (dann gilt: offener PR, nichts geht verloren),
4. keine Lektion steckt noch in docs/LEKTIONEN_VORSCHLAEGE.md oder docs/GEHIRN_NACHTRAG.md (jede Zeile ist
   übertragen ✅, nur Projekt 📁 oder verworfen ✗),
5. docs/features.json (falls vorhanden): alle Anforderungen bestanden,
6. Betriebs-App (wird von anderen installiert): gültige Betriebsprobe in docs/uebergabe/BETRIEBSPROBE.md
   (Prüfung wie in der Schranke, schranke/betriebsprobe.py),
7. jede Aufgabe in docs/ZIEL.md ist abgehakt (- [x]); die Liste enthält jede Anweisung von Simon, auch Nachträge
   (Simon, 02.12.2026: „die Hälfte wurde vergessen“). docs/ZIEL.md liegt im Repo und übersteht Neustarts.

  python3 ziel_pruefen.py [projektordner] [--json]
Exit 0 = Ziel erfüllt, 1 = offen (Liste der offenen Punkte).
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schranke import betriebsprobe  # noqa: E402

OFFENE_LEKTION = re.compile(r"^\s*-\s+(?!.*(✅|📁|✗)).*\S", re.M)


def git(ordner, *args):
    try:
        r = subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=15,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def lesen(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


ZIEL = "docs/ZIEL.md"


def ziel_aktiv(ordner):
    """True, wenn ein offenes Ziel existiert (docs/ZIEL.md mit „Status: offen“ oder alte Datei .dev-team/ziel)."""
    text = lesen(os.path.join(ordner, ZIEL))
    if text and re.search(r"^Status:\s*offen", text, re.M | re.I):
        return True
    return os.path.isfile(os.path.join(ordner, ".dev-team", "ziel"))


def offene_aufgaben(ordner):
    text = lesen(os.path.join(ordner, ZIEL))
    return [m.strip() for m in re.findall(r"^\s*-\s*\[\s\]\s*(.+)$", text, re.M)
            if not m.strip().startswith("<")]


def offene_punkte(ordner):
    offen = []
    aufgaben = offene_aufgaben(ordner)
    if aufgaben:
        offen.append(f"{len(aufgaben)} Aufgaben in {ZIEL} nicht abgehakt: " + "; ".join(a[:80] for a in aufgaben[:6])
                     + (" …" if len(aufgaben) > 6 else ""))
    if git(ordner, "rev-parse", "--git-dir") is None:
        return ["kein Git-Projekt – Ziel nicht prüfbar"]
    status = git(ordner, "status", "--porcelain") or ""
    ungespeichert = [z for z in status.splitlines() if z.strip() and ".dev-team/" not in z]
    if ungespeichert:
        offen.append(f"{len(ungespeichert)} ungespeicherte Dateien – committen")
    zweig = git(ordner, "rev-parse", "--abbrev-ref", "HEAD") or "?"
    haupt = None
    for n in ("origin/main", "origin/master"):
        if git(ordner, "rev-parse", "--verify", "-q", n):
            haupt = n
            break
    if git(ordner, "remote"):
        oben = git(ordner, "rev-parse", "--verify", "-q", f"origin/{zweig}")
        if zweig not in ("main", "master"):
            if not oben:
                offen.append(f"Zweig {zweig} ist nicht gepusht – pushen und Entwurfs-PR anlegen")
            elif (git(ordner, "rev-list", "--count", f"origin/{zweig}..HEAD") or "0") != "0":
                offen.append(f"Zweig {zweig} hat Commits, die nicht gepusht sind – pushen")
        elif haupt and (git(ordner, "rev-list", "--count", f"{haupt}..HEAD") or "0") != "0":
            offen.append("main hat lokale Commits, die nicht gepusht sind – pushen")
        if haupt and zweig not in ("main", "master"):
            vor = git(ordner, "rev-list", "--count", f"{haupt}..HEAD") or "0"
            if vor != "0":
                nur_simon = lesen(os.path.join(ordner, "docs", "OFFENE_FRAGEN.md"))
                block = nur_simon.split("Nur Simon", 1)[1] if "Nur Simon" in nur_simon else ""
                if zweig not in block:
                    offen.append(f"{vor} Commits auf {zweig} sind nicht auf main – mit grüner Schranke zusammenführen "
                                 f"(oder, wenn es eine Auslieferung ist, die nur Simon freigeben darf: PR offen lassen "
                                 f"und den Zweig unter „Nur Simon“ in docs/OFFENE_FRAGEN.md eintragen)")
    for datei in ("docs/LEKTIONEN_VORSCHLAEGE.md", "docs/GEHIRN_NACHTRAG.md"):
        rest = OFFENE_LEKTION.findall(lesen(os.path.join(ordner, datei)))
        if rest:
            offen.append(f"{len(rest)} Einträge in {datei} noch nicht übertragen – ins Gehirn schreiben "
                         f"(scripts/gehirn.py lektion) bzw. ins Plugin, dann mit ✅ markieren")
    feats = lesen(os.path.join(ordner, "docs", "features.json"))
    if feats:
        try:
            liste = json.loads(feats).get("features", [])
            nicht = [f.get("id", "?") for f in liste if not f.get("passes")]
            if nicht:
                offen.append(f"Feature-Liste: {len(nicht)} Anforderungen nicht bestanden ({', '.join(nicht[:5])})")
        except ValueError:
            offen.append("docs/features.json ist kein gültiges JSON")
    try:
        konfig = json.loads(lesen(os.path.join(ordner, ".claude", "dev-team.json")) or "{}")
    except ValueError:
        konfig = {}
    ist, grund = betriebsprobe.ist_betriebs_app(ordner, konfig if isinstance(konfig, dict) else {})
    if ist:
        fehler = betriebsprobe.probe_fehler(ordner)
        if fehler:
            offen.append(f"Betriebs-App ({grund}) ohne gültige Betriebsprobe: {'; '.join(fehler[:4])} – Ablauf "
                         f"skills/uebergabe/betriebsprobe.md")
    return offen


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ordner = args[0] if args else os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    offen = offene_punkte(ordner)
    if "--json" in sys.argv:
        print(json.dumps({"erfuellt": not offen, "offen": offen}, ensure_ascii=False))
    elif offen:
        print("Ziel noch nicht erfüllt:")
        for o in offen:
            print(f"- {o}")
    else:
        print("Ziel erfüllt: alles gespeichert, gepusht, auf main, Lektionen übertragen.")
    return 0 if not offen else 1


if __name__ == "__main__":
    sys.exit(main())
