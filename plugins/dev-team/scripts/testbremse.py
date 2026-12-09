#!/usr/bin/env python3
"""PreToolUse-Hook (Bash/PowerShell): Testbremse gegen Kostenfresser (seit 3.69).

Simon, 09.12.2026: „sowas muss das team auch vorbeugen“ – volle Testläufe bei jeder Kleinigkeit, mehrmals pro Paket,
mit langen Ausgaben, fressen Zeit und Kontingent. Regeln als Text halten das nachweislich schlecht, deshalb mechanisch:

1. **Gleicher Stand, gleicher Lauf → gesperrt.** Läuft die volle Testsuite auf genau dem Stand, auf dem sie schon lief
   (gleicher Commit, gleiche ungespeicherte Änderungen), wird der Befehl abgelehnt: Das Ergebnis von vorhin gilt.
   Absichtlich wiederholen (z. B. wackliger Test): `DEV_TEAM_TESTS_ERNEUT=1 <befehl>`.
2. **Ab dem zweiten vollen Lauf im Auftrag → Hinweis:** während der Arbeit nur die betroffenen Tests, die volle Suite
   einmal am Ende (über die Schranke `pruefe-tests.sh`, die diese Bremse nicht trifft).
3. **Lange Ausgabe → Hinweis:** ab dem zweiten vollen Lauf ohne `-q`, `--silent`, `| tail` o. Ä. kommt zusätzlich der
   Hinweis, die Ausgabe kurz zu halten. Der erste volle Lauf bleibt immer ohne Hinweis.

„Volle Suite“ heißt: genau der `testbefehl` aus `.claude/dev-team.json`, oder ein üblicher Gesamt-Aufruf ohne Auswahl
(`pytest` ohne Datei, `-k` oder `::`; `npm test`; `unittest discover`; `go test ./...`; `cargo test` ohne Filter;
`dotnet test`; `vendor/bin/phpunit` ohne Datei). Ein Aufruf mit Datei, Muster oder Testname ist nie gebremst.

Der Stand wird je Sitzung und Agent (Hook-Felder `session_id`, `agent_id`) und je Arbeitsordner im Git-Verzeichnis gemerkt – ein frischer Prüfer darf also immer selbst testen – (`<git-dir>/dev-team-testlauf.json`), nie im Projekt.
Ohne Git: nichts merken, kein Hinweis. Fehler im Hook lassen den Befehl immer durch.
Ausgabe: gesperrt → Grund auf stderr, Exit 2; Hinweis → JSON mit additionalContext; sonst nichts.
"""
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

ERNEUT = "DEV_TEAM_TESTS_ERNEUT=1"
KURZ = re.compile(r"(\s-q\b|\s--quiet\b|\s-qq\b|--silent\b|\s-s\b.*--reporter|--reporter[= ](dot|min|summary)"
                  r"|\|\s*(tail|head|grep|wc)\b|--tb=(no|line|short)\b|>\s*\S+|--no-summary|-v0\b|--verbosity[= ]q)", re.I)


def _git(args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=10)
    return r.stdout if r.returncode == 0 else None


def konfig_testbefehl(wurzel):
    try:
        with open(os.path.join(wurzel, ".claude", "dev-team.json"), encoding="utf-8") as f:
            return (json.load(f).get("testbefehl") or "").strip()
    except (OSError, ValueError):
        return ""


def _teile(befehl):
    """Einzelbefehle einer Zeile (an ; && || | getrennt), ohne vorangestellte Umgebungsvariablen."""
    stuecke = re.split(r"\s*(?:&&|\|\||;|\|)\s*", befehl)
    aus = []
    for s in stuecke:
        try:
            w = shlex.split(s)
        except ValueError:
            w = s.split()
        while w and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", w[0]):
            w = w[1:]
        # Umleitungen (2>&1, > datei, 2> /dev/null) gehören nicht zu den Argumenten
        ohne, i = [], 0
        while i < len(w):
            if re.match(r"^\d*(>>?|<)(&\d+)?$", w[i]):
                i += 2 if not re.search(r"&\d+$", w[i]) else 1
                continue
            if re.match(r"^\d*(>>?|<)\S", w[i]):
                i += 1
                continue
            ohne.append(w[i])
            i += 1
        w = ohne
        if w:
            aus.append(w)
    return aus


def _ist_auswahl(wort):
    """Wählt dieses Argument einzelne Tests aus (Datei, Testname, Muster)?"""
    return ("::" in wort or re.search(r"\.(py|js|ts|mjs|cjs|jsx|tsx|go|rs|php|cs)$", wort) is not None
            or re.search(r"(^|/)test_[^/]*$", wort) is not None)


def ist_volle_suite(befehl, testbefehl=""):
    """True, wenn der Befehl die ganze Testsuite startet (ohne Auswahl einzelner Tests)."""
    if testbefehl:
        norm = " ".join(testbefehl.split())
        for w in _teile(befehl):
            if " ".join(w) == norm:
                return True
    for w in _teile(befehl):
        kopf = os.path.basename(w[0])
        rest = w[1:]
        if kopf in ("python", "python3", "py") and rest[:2] == ["-m", "pytest"]:
            kopf, rest = "pytest", rest[2:]
        elif kopf in ("python", "python3", "py") and rest[:2] == ["-m", "unittest"]:
            if "discover" in rest and not any(a == "-p" for a in rest):
                return True
            continue
        if kopf == "pytest":
            if any(a in ("-k", "--lf", "--last-failed", "--deselect") or a.startswith("-k") for a in rest):
                continue
            if any(_ist_auswahl(a) for a in rest if not a.startswith("-")):
                continue
            return True
        if kopf in ("npm", "pnpm", "yarn", "bun"):
            sub = [a for a in rest if not a.startswith("-")]
            if sub[:1] == ["test"] or sub[:2] == ["run", "test"]:
                # alles nach "--" oder ein Datei-/Muster-Argument wählt aus
                extra = rest[rest.index("--") + 1:] if "--" in rest else sub[1 if sub[:1] == ["test"] else 2:]
                if not any(not a.startswith("-") or a.startswith(("-t", "--testNamePattern", "--grep")) for a in extra):
                    return True
            continue
        if kopf == "go" and rest[:1] == ["test"]:
            if "-run" not in rest and any(a in ("./...", "...") for a in rest):
                return True
            continue
        if kopf == "cargo" and rest[:1] == ["test"]:
            if not [a for a in rest[1:] if not a.startswith("-")]:
                return True
            continue
        if kopf == "dotnet" and rest[:1] == ["test"]:
            if "--filter" not in rest:
                return True
            continue
        if kopf == "phpunit" or w[0].endswith("vendor/bin/phpunit"):
            if not any(_ist_auswahl(a) or a == "--filter" for a in rest):
                return True
    return False


def stand(wurzel):
    """Fingerabdruck des Arbeitsstands: Commit plus ungespeicherte Änderungen (inkl. neuer Dateien)."""
    kopf = _git(["rev-parse", "HEAD"], wurzel) or "ohne-commit"
    status = _git(["status", "--porcelain", "--untracked-files=all"], wurzel) or ""
    diff = _git(["diff", "HEAD"], wurzel) or ""
    h = hashlib.sha256()
    h.update(kopf.encode())
    h.update(status.encode())
    h.update(diff.encode())
    for zeile in status.splitlines():
        if zeile.startswith("??"):
            pfad = os.path.join(wurzel, zeile[3:].strip())
            try:
                if os.path.isfile(pfad) and os.path.getsize(pfad) < 2_000_000:
                    with open(pfad, "rb") as f:
                        h.update(f.read())
            except OSError:
                pass
    return h.hexdigest()


def entscheide(befehl, cwd, jetzt=None, wer="haupt"):
    """Liefert (art, text): art ist 'sperren', 'hinweis' oder None."""
    jetzt = jetzt or datetime.datetime.now()
    wurzel = (_git(["rev-parse", "--show-toplevel"], cwd) or "").strip()
    testbefehl = konfig_testbefehl(wurzel) if wurzel else ""
    if not ist_volle_suite(befehl, testbefehl):
        return None, ""
    hinweise = []
    if not KURZ.search(" " + befehl):
        hinweise.append("Testausgabe kurz halten (z. B. `-q`, `--tb=short` oder `2>&1 | tail -n 40`): lange Ausgaben "
                        "kosten Kontext und Kontingent.")
    if not wurzel:
        return None, ""
    gitdir = (_git(["rev-parse", "--absolute-git-dir"], cwd) or "").strip()
    datei = os.path.join(gitdir, "dev-team-testlauf.json") if gitdir else ""
    try:
        alle = json.load(open(datei, encoding="utf-8")) if datei and os.path.exists(datei) else {}
    except (OSError, ValueError):
        alle = {}
    if not isinstance(alle, dict) or "stand" in alle:
        alle = {}
    # Je Sitzung bzw. Agent getrennt: Ein frischer Prüfer hat das Ergebnis des Projektleiters nie gesehen und
    # muss selbst testen dürfen (Messlauf 3.69: Reviewer gesperrt, „Ihr Ergebnis habe ich nicht gesehen“).
    alt = alle.get(wer) or {}
    fp = stand(wurzel)
    if fp == alt.get("stand") and ERNEUT not in befehl:
        return "sperren", (
            "Testbremse: Die volle Testsuite lief um %s schon auf genau diesem Stand (keine Datei geändert). "
            "Das Ergebnis von dort gilt. Nach einer Änderung nur die betroffenen Tests laufen lassen; die volle Suite "
            "einmal am Ende über die Schranke. Absichtlich wiederholen: `%s <befehl>`." % (alt.get("zeit", "?"), ERNEUT))
    anzahl = int(alt.get("anzahl", 0)) + 1
    try:
        with open(datei, "w", encoding="utf-8") as f:
            alle[wer] = {"stand": fp, "zeit": jetzt.strftime("%H:%M"), "anzahl": anzahl}
            json.dump(dict(list(alle.items())[-50:]), f)
    except OSError:
        pass
    if anzahl < 2:
        return None, ""  # der erste volle Lauf bleibt ohne Hinweis
    if anzahl >= 2:
        hinweise.insert(0, "Das ist der %d. volle Testlauf in diesem Arbeitsordner. Während der Arbeit nur die "
                           "betroffenen Tests (Datei, Testname oder Muster), die volle Suite einmal am Ende über die "
                           "Schranke `pruefe-tests.sh`." % anzahl)
    return ("hinweis", " ".join(hinweise)) if hinweise else (None, "")


def main():
    try:
        daten = json.loads(sys.stdin.read() or "{}")
        befehl = (daten.get("tool_input") or {}).get("command") or ""
        cwd = daten.get("cwd") or os.getcwd()
        wer = "%s/%s" % (daten.get("session_id") or "-", daten.get("agent_id") or "haupt")
        art, text = entscheide(befehl, cwd, wer=wer)
    except Exception:  # noqa: BLE001 – ein Fehler im Hook darf nie einen Befehl blockieren
        return 0
    if art == "sperren":
        print(text, file=sys.stderr)
        return 2
    if art == "hinweis":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": text}},
                         ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
