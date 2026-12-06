#!/usr/bin/env python3
"""Weitermachen nach einer Unterbrechung (Nutzungslimit, Sitzungsende, abgestürzter Container).

Simon, 06.12.2026: „Ich schreibe rein, ich brauche die und die Software, und er baut drei Tage durch, dann ist es
fertig.“ Dazwischen liegen 5-Stunden-Limits und Sitzungswechsel. Eine neue Sitzung soll mit einem kurzen Satz
(„weiter“) genau dort weitermachen, wo die alte stand – ohne dass Simon etwas erklären muss.

Liest nur, was im Projekt liegt, ohne KI und ohne Netz:
  - docs/ZIEL.md (Status, offene Haken, Budget-Zeile), docs/SITZUNGSUEBERGABE.md (nächster Schritt),
    Kasten in docs/STATUS.md („Als Nächstes“),
  - git: Zweig, letzter Commit, Ungesichertes, nicht gepushte Commits, offene Paketzweige und Worktrees,
  - .dev-team/kennzahlen.jsonl: Agenten mit Start, aber ohne Ende (vom Limit abgebrochen → fortsetzen).
Stellt wieder her, was in einem frischen Container fehlt (nur aus Dateien im Repo, die Simons Auftrag festhalten):
  - .dev-team/budget aus docs/ZIEL.md (z. B. „Budget: lang“ oder Simons wörtlicher Auftrag), wenn die Datei fehlt.
    Die Zählung beginnt dann in diesem Container neu (die alten Zählerstände lagen im alten Container).
Kostet nichts: kein Netz, kein Agent, kein Weck-Termin. Einen Weck-Termin legt nur der Projektleiter an, und nur so,
wie es der Skill auftrag sagt (Simon weiß davon, er steht in docs/ZIEL.md).

  python3 weitermachen.py [projektordner]      # Stand-Kasten auf stdout; nichts, wenn kein Auftrag offen ist
Exit immer 0 (läuft im Sitzungsstart).
"""
import json
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import budget  # noqa: E402

FENSTER_AGENTEN = 24 * 3600


def _lies(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def _git(ordner, *args):
    try:
        r = subprocess.run(["git", "-C", ordner, *args], capture_output=True, text=True, timeout=8,
                           env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def ziel(projekt):
    """-> (offen: bool, offene_haken: list, erledigt: int, text)"""
    text = _lies(os.path.join(projekt, "docs", "ZIEL.md"))
    if not text:
        return False, [], 0, ""
    offen = bool(re.search(r"^Status:\s*offen", text, re.I | re.M))
    haken = [z.strip()[6:].strip() for z in text.splitlines() if re.match(r"^\s*-\s*\[\s\]", z) and "<" not in z]
    erledigt = len([z for z in text.splitlines() if re.match(r"^\s*-\s*\[[xX]\]", z)])
    return offen, haken, erledigt, text


def naechster_schritt(projekt):
    """Erster Inhaltssatz unter „## Nächster Schritt“ in der Übergabe, dazu deren Alter in Stunden."""
    pfad = os.path.join(projekt, "docs", "SITZUNGSUEBERGABE.md")
    text = _lies(pfad)
    if not text:
        return None, None
    m = re.search(r"^##\s*N(?:ä|ae)chster Schritt\s*\n(.*?)(?=^##|\Z)", text, re.M | re.S)
    satz = None
    if m:
        for z in m.group(1).splitlines():
            z = z.strip()
            if z and not z.lower().startswith(("genau ein satz", "z. b.", "z.b.")):
                satz = z
                break
    try:
        alter = (time.time() - os.path.getmtime(pfad)) / 3600
    except OSError:
        alter = None
    return satz, alter


def als_naechstes(projekt):
    text = _lies(os.path.join(projekt, "docs", "STATUS.md"))
    m = re.search(r"\*\*Als N(?:ä|ae)chstes:\*\*\s*([^·\n]+)", text)
    wert = m.group(1).strip() if m else ""
    return None if not wert or wert.startswith("[") else wert


def git_stand(projekt):
    """-> dict mit zweig, commit, betreff, ungesichert, nicht_gepusht, pakete (Liste Texte)"""
    if _git(projekt, "rev-parse", "--git-dir") is None:
        return {}
    zweig = _git(projekt, "branch", "--show-current") or "(kein Zweig)"
    letzter = (_git(projekt, "log", "-1", "--format=%h %cr: %s") or "").strip()
    status = _git(projekt, "status", "--porcelain") or ""
    ungesichert = [z for z in status.splitlines() if z.strip() and ".dev-team/" not in z]
    vorne = _git(projekt, "rev-list", "--count", "@{u}..HEAD")
    nicht_gepusht = int(vorne) if vorne and vorne.isdigit() else None
    pakete = []
    for zeile in (_git(projekt, "for-each-ref", "--format=%(refname:short)", "refs/heads/") or "").splitlines():
        z = zeile.strip()
        if not z or z == zweig or z in ("main", "master") or z.startswith("dev-team-verdeckt"):
            continue
        n = _git(projekt, "rev-list", "--count", "HEAD.." + z)
        if n and n.isdigit() and int(n) > 0:
            pakete.append("%s (%s Commit%s, nicht im Arbeitszweig)" % (z, n, "" if n == "1" else "s"))
    return {"zweig": zweig, "letzter": letzter, "ungesichert": len(ungesichert), "nicht_gepusht": nicht_gepusht,
            "pakete": pakete[:8]}


def abgebrochene_agenten(projekt, jetzt=None):
    """Rollen mit mehr Starts als Enden in den letzten 24 Stunden (das Limit beendet Agenten ohne Ende-Meldung)."""
    jetzt = int(jetzt or time.time())
    starts, enden = {}, {}
    for zeile in _lies(os.path.join(projekt, ".dev-team", "kennzahlen.jsonl")).splitlines():
        try:
            d = json.loads(zeile)
            ts = int(d.get("ts", 0))
        except (ValueError, TypeError, AttributeError):
            continue
        if ts < jetzt - FENSTER_AGENTEN:
            continue
        agent = str(d.get("agent", "") or "?")
        if d.get("ereignis") == "start":
            starts[agent] = starts.get(agent, 0) + 1
        elif d.get("ereignis") == "ende":
            enden[agent] = enden.get(agent, 0) + 1
    return sorted("%s ×%d" % (a, n - enden.get(a, 0)) for a, n in starts.items() if n > enden.get(a, 0))


def budget_wiederherstellen(projekt, ziel_text):
    """Fehlt .dev-team/budget (frischer Container), aus docs/ZIEL.md übernehmen. -> Text oder None."""
    if os.path.isfile(os.path.join(projekt, ".dev-team", "budget")) or not ziel_text:
        return None
    if budget.merken(projekt, ziel_text) is None:
        return None
    wert = _lies(os.path.join(projekt, ".dev-team", "budget")).strip()
    return ("Budget aus docs/ZIEL.md wiederhergestellt: %s (.dev-team/budget). Die Zählung beginnt in diesem Container "
            "neu; den bisherigen Verbrauch nennt docs/AGENTEN_LOG.md." % wert)


def kasten(projekt, jetzt=None):
    offen, haken, erledigt, ziel_text = ziel(projekt)
    satz, alter = naechster_schritt(projekt)
    if not offen and satz is None:
        return ""
    zeilen = ["## Weitermachen – Stand des unterbrochenen Auftrags (scripts/weitermachen.py)"]
    if offen:
        zeilen.append("- **Ziel:** offen (docs/ZIEL.md) – %d erledigt, %d offen%s" % (
            erledigt, len(haken), ("; nächster Haken: " + haken[0]) if haken else ""))
    if satz:
        zeilen.append("- **Nächster Schritt** (docs/SITZUNGSUEBERGABE.md%s): %s" % (
            ", vor %d h geschrieben" % round(alter) if alter is not None else "", satz))
    weiter = als_naechstes(projekt)
    if weiter:
        zeilen.append("- **Als Nächstes** (docs/STATUS.md): " + weiter)
    g = git_stand(projekt)
    if g:
        teile = ["Zweig %s" % g["zweig"]]
        if g["letzter"]:
            teile.append("letzter Commit " + g["letzter"])
        if g["ungesichert"]:
            teile.append("%d ungesicherte Datei(en) – zuerst ansehen, nicht verwerfen" % g["ungesichert"])
        if g["nicht_gepusht"]:
            teile.append("%d Commit(s) nicht gepusht" % g["nicht_gepusht"])
        zeilen.append("- **Git:** " + "; ".join(teile))
        if g["pakete"]:
            zeilen.append("- **Offene Pakete** (Zweige mit Arbeit, die noch nicht im Arbeitszweig ist): "
                          + ", ".join(g["pakete"]))
    weg = abgebrochene_agenten(projekt, jetzt)
    if weg:
        zeilen.append("- **Abgebrochene Agenten** (Start ohne Ende, letzte 24 h): %s → mit einer Nachricht an den "
                      "Agenten fortsetzen (er hat seinen Verlauf), nicht neu starten; geht das nicht, frischer Agent "
                      "ab dem letzten Commit seines Zweigs." % ", ".join(weg))
    wieder = budget_wiederherstellen(projekt, ziel_text)
    if wieder:
        zeilen.append("- " + wieder)
    if os.path.isfile(os.path.join(projekt, ".dev-team", "budget")) or os.path.isfile(
            os.path.join(projekt, ".claude", "dev-team.json")):
        zeilen.append("- **" + budget.bericht(projekt, jetzt).split(";")[0] + "**")
    zeilen.append("Projektleiter: ohne Rückfrage am nächsten Schritt weiterarbeiten. Nach jedem Abschnitt Stand "
                  "sichern (STATUS-Kasten, Übergabe, Haken in ZIEL; committen, Arbeitszweig pushen).")
    return "\n".join(zeilen)


def main(argv):
    projekt = argv[0] if argv else (os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
    try:
        text = kasten(projekt)
    except Exception:  # läuft im Sitzungsstart: nie die Sitzung stören
        return 0
    if text:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
