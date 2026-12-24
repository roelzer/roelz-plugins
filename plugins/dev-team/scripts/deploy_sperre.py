#!/usr/bin/env python3
"""PreToolUse-Hook (Bash/PowerShell): die eine Veröffentlichen-Sperre des Dev-Teams (seit 3.58).

Vorher gab es vier: die Deploy-Sperre des Dev-Teams (nur mit grüner Schranke) und je eine im Website-, CI- und
Spiele-Bauer (nur nach Simons Ja). Jetzt gilt überall dieselbe Bedingung:

    Veröffentlichen ohne Rückfrage nur, wenn (1) die Prüfung für genau diesen Stand grün ist
    und (2) Simons Satz vorliegt, der das Veröffentlichen verlangt.

- Prüfung nicht grün → gesperrt (bei echten Deploy-Befehlen). Bei `git push`, `rsync`, `scp` in einem Fach-Ordner
  fragt Claude Code Simon, denn das kann auch ein normaler Code-Push sein. Ausnahme seit 3.94: `git push` eines
  Arbeitszweigs (`claude/…`, `dev-team/…`) nach origin ist nie live und läuft ohne Frage; steht das Ziel nicht im
  Befehl, sperrt sie mit Hinweis an Claude, statt Simon zu fragen.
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

Seit 3.59 (Gegenprobe S12): Hat das Projekt ein GitHub-Repo, reicht die lokale Datei nicht mehr – sie ist nur noch
Vorprüfung. Veröffentlichen und Zusammenführen nach `main` (git merge auf main, gh pr merge, gh api …/pulls/<n>/merge,
curl auf dieselbe Adresse) brauchen zusätzlich einen grünen Prüflauf auf GitHub für genau diesen Commit
(scripts/nachweis.py). Den kann kein Agent schreiben, nur GitHub Actions. Ohne GitHub-Repo bleibt es bei der Datei.

Ausgabe: gesperrt → Begründung auf stderr, Exit 2. Rückfrage/erlaubt → JSON mit permissionDecision. Sonst nichts.
Ehrlich: Eine Befehls-Sperre fängt bekannte Befehle, keine Umwege über eigene Programme.
"""
import json
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auftraggeber  # noqa: E402
import nachweis  # noqa: E402
from schranke import befunde as rote_befunde  # noqa: E402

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


def satz_muster():
    """Zeile „Simon: …“ – oder mit dem eingestellten Auftraggeber (auftraggeber.py) genau dessen Name."""
    if not auftraggeber.anderer():
        return SATZ
    return re.compile(r"^\s*[-*]?\s*%s\s*:\s*\S" % auftraggeber.namen_muster(), re.I | re.M)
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
        return bool(satz_muster().search(open(datei, encoding="utf-8", errors="replace").read()))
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
    return github_gruen(w, commit)


def github_gruen(w, commit):
    """Mit GitHub-Repo: der Prüflauf auf GitHub muss für den Commit grün sein (nicht vom Agenten schreibbar)."""
    if not nachweis.github_repo(w):
        return None
    return nachweis.check_gruen(w, commit)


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


# --- Zusammenführen nach main (seit 3.59) --------------------------------------------------------------------------

HAUPTZWEIGE = ("main", "master")
GIT_MERGE = re.compile(r"(?:^|[;&|(\n]|\$\()\s*(?:\w+=\S*\s+)*git((?:\s+(?:-C\s+\S+|-c\s+\S+|--no-pager|--git-dir=\S+))*)\s+merge(?=\s|$|[;&|)])([^;&|\n)]*)")
GH_PR_MERGE = re.compile(r"\bgh\s+pr\s+merge\b([^;&|\n]*)")
API_MERGE = re.compile(r"(?:repos/([^/\s'\"]+)/([^/\s'\"]+)/)?pulls/(\d+)/merge\b")
API_DIREKT = re.compile(r"\bgh\s+api\b[^;&|\n]*repos/[^/\s]+/[^/\s]+/merges\b")


def _unquote(t):
    return t.strip().strip("'\"")


def _git_merges_auf_main(befehl, ordner, w):
    """[(ziel_ordner, zweig_auf_dem_man_steht, quellen)] je `git merge` in einen Hauptzweig; Merges in Arbeitszweige
    und --abort/--quit/--continue fallen weg."""
    treffer = []
    for m in GIT_MERGE.finditer(befehl):
        optionen, rest = m.group(1) or "", m.group(2) or ""
        ziel = w
        c = re.search(r"-C\s+(\S+)", optionen)
        if c:
            ziel = os.path.normpath(os.path.join(ordner, _unquote(c.group(1))))
        teile = rest.split()
        if any(t in ("--abort", "--quit", "--continue") for t in teile):
            continue
        zweig = git(ziel, "rev-parse", "--abbrev-ref", "HEAD")
        vorher = re.findall(r"\bgit\s+(?:checkout|switch)\s+(?:-[a-zA-Z]+\s+)*([^\s;&|-][^\s;&|]*)", befehl[:m.start()])
        if vorher:
            if _unquote(vorher[-1]) not in HAUPTZWEIGE:
                continue   # im selben Befehl erst auf einen Arbeitszweig gewechselt
        elif not zweig or zweig.returncode != 0 or zweig.stdout.strip() not in HAUPTZWEIGE:
            continue   # Merge in einen Arbeitszweig (z. B. git merge main): kein Einwand
        quellen = [_unquote(t) for t in teile if not t.startswith("-")]
        # -m "Nachricht": das Wort nach -m ist keine Quelle
        for i, t in enumerate(teile):
            if t in ("-m", "-F", "--strategy", "-s", "-X") and i + 1 < len(teile):
                n = _unquote(teile[i + 1])
                if n in quellen:
                    quellen.remove(n)
        treffer.append((ziel, zweig.stdout.strip() if zweig else "main", quellen, teile))
    return treffer


def rote_befunde_sperre(befehl, ordner):
    """Seit 3.64: Merge nach main gesperrt, solange ein Reviewer-Bericht mit Urteil 🔴 offen ist
    (scripts/schranke/befunde.py). Gilt auch ohne GitHub-Repo und im Weg Leicht. None = kein Einwand."""
    if "merge" not in befehl:
        return None
    w = wurzel(ordner) or ordner
    if not os.path.isfile(os.path.join(w, ".claude", "dev-team.json")):
        return None
    pruefen_fuer = []   # (ordner, kopf des Zweigs, der nach main kommt – None, wenn unbekannt)
    for ziel, _, quellen, _t in _git_merges_auf_main(befehl, ordner, w):
        for q in quellen:
            sha = git(ziel, "rev-parse", "--verify", "-q", q + "^{commit}") if "$" not in q and "`" not in q else None
            pruefen_fuer.append((ziel, sha.stdout.strip() if sha and sha.returncode == 0 else None))
    if GH_PR_MERGE.search(befehl) or API_MERGE.search(befehl):
        pruefen_fuer.append((w, None))   # Kopf des Pull Requests liegt auf GitHub; Berichte ab Abzweig von HEAD
    offen = []
    for ziel, kopf in pruefen_fuer:
        seit = rote_befunde.seit_abzweig(ziel, kopf or "HEAD")
        for name, grund in rote_befunde.offene_rote(rote_befunde.hauptordner_von(ziel), ziel, seit, kopf):
            if name not in [n for n, _ in offen]:
                offen.append((name, grund))
    if not offen:
        return None
    return ("deny", "Schwerer Befund offen – kein Merge nach main: " + "; ".join(
        "docs/pruefberichte/%s hat Urteil 🔴 (%s)" % (n, g) for n, g in offen[:3]) + ". " + rote_befunde.BEFUND_HILFE)


def merge_sperre(befehl, ordner):
    """Merge nach main nur mit grünem Prüflauf auf GitHub für den Kopf des Zweigs. None = kein Einwand."""
    if "merge" not in befehl:
        return None
    w = wurzel(ordner) or ordner
    if not os.path.isfile(os.path.join(w, ".claude", "dev-team.json")):
        return None
    repo = nachweis.github_repo(w)
    if not repo:
        return None   # ohne GitHub kein Nachweis von außen; lokale Schranke gilt (Lücke S12 dort offen, ehrlich)
    gruende = []
    for ziel, zweig, quellen, _t in _git_merges_auf_main(befehl, ordner, w):
        if not quellen:
            gruende.append("git merge auf %s ohne erkennbaren Zweig – Zweig ausschreiben." % zweig)
            continue
        for q in quellen:
            if "$" in q or "`" in q:
                gruende.append("git merge auf main mit Zweig aus einer Variablen (%s) – Zweig ausschreiben." % q)
                continue
            sha = git(ziel, "rev-parse", "--verify", "-q", q + "^{commit}")
            if not sha or sha.returncode != 0:
                gruende.append("Zweig %s nicht gefunden." % q)
                continue
            g = nachweis.check_gruen(ziel, sha.stdout.strip(), repo)
            if g:
                gruende.append("Zweig %s: %s" % (q, g))
    for m in GH_PR_MERGE.finditer(befehl):
        args = [_unquote(t) for t in m.group(1).split() if not t.startswith("-")]
        sha, basis = nachweis.pr_kopf(w, args[0] if args else None)
        if not sha:
            gruende.append("Pull Request nicht abrufbar (%s)." % basis)
        elif basis in HAUPTZWEIGE or basis is None:
            g = nachweis.check_gruen(w, sha, repo)
            if g:
                gruende.append(g)
    for m in API_MERGE.finditer(befehl):
        r = (m.group(1), m.group(2)) if m.group(1) and "{" not in m.group(1) else repo
        sha, basis = nachweis.pr_kopf(w, m.group(3), r)
        if not sha:
            gruende.append("Pull Request %s nicht abrufbar (%s)." % (m.group(3), basis))
        elif basis in HAUPTZWEIGE or basis is None:
            g = nachweis.check_gruen(w, sha, r)
            if g:
                gruende.append("Pull Request %s: %s" % (m.group(3), g))
    if API_DIREKT.search(befehl):
        gruende.append("Direktes Zusammenführen über die GitHub-API (…/merges) umgeht den Pull Request. Immer per "
                       "Pull Request mit grünem Prüflauf.")
    if not gruende:
        return None
    return ("deny", "Zusammenführen nach main nur mit grünem Prüflauf auf GitHub (Nachweis, den kein Agent schreiben "
                    "kann): " + " ".join(gruende))


GH_SQUASH = re.compile(r"^(--squash|--rebase|-[a-zA-Z]*[sr][a-zA-Z]*)(=.*)?$")
METHODE = re.compile(r"merge_?method\W{0,4}(\$?\w+)", re.I)


def _woerter(text):
    """Wörter wie die Shell sie sieht (Anführungszeichen beachtet); bei kaputtem Quoting grob nach Leerzeichen."""
    try:
        return shlex.split(text, posix=True)
    except ValueError:
        return text.split()


def _optionen(woerter):
    """Nur Optionen, nicht ihre Werte: nach -m/-b/-t/--subject/--body/-F … gehört das nächste Wort dem Text."""
    mit_wert = {"-m", "-F", "-b", "-t", "--subject", "--body", "--body-file", "--author-email", "--match-head-commit",
                "--file", "-X", "--strategy", "--strategy-option", "-s"}
    raus, i = [], 0
    while i < len(woerter):
        w = woerter[i]
        if w.startswith("-"):
            raus.append(w)
            if w in mit_wert and i + 1 < len(woerter):
                i += 1
        i += 1
    return raus


API_PFAD = re.compile(r"pulls/[^/\s'\"]+/merge\b")


def _befehlswoerter(rest):
    """Wörter eines Befehls bis zum ersten ; | & außerhalb von Anführungszeichen."""
    lex = shlex.shlex(rest, posix=True, punctuation_chars=";&|")
    lex.whitespace_split = True
    woerter = []
    try:
        for t in lex:
            if t and set(t) <= set(";&|"):
                break
            woerter.append(t)
    except ValueError:
        woerter = rest.split()
    return woerter


def merge_art_sperre(befehl, ordner):
    """Seit 3.92 (Einsatz 22.12.2026: sieben PRs per Squash, main sieben Mal rot): nach main nur mit Merge-Commit.
    Squash, Rebase und Vorspulen verlieren die Paketgrenze, die die Schranke auf main prüft. Gilt in jedem
    Dev-Team-Projekt, auch ohne GitHub-Repo und auch bei grünem Prüflauf. None = kein Einwand.
    API: nur ausdrücklich merge_method=merge (fehlt sie, über --input oder als Variable → gesperrt)."""
    graphql_datei = re.search(r"\bgraphql\b", befehl) and re.search(r"=@|--input|\$\(|`|=\"?\$\w", befehl)
    if "merge" not in befehl.lower() and not graphql_datei:
        return None
    w = wurzel(ordner) or ordner
    if not os.path.isfile(os.path.join(w, ".claude", "dev-team.json")):
        return None
    gruende = []
    flach = befehl.replace("\\\n", " ")
    for m in re.finditer(r"\bgh\s+pr\s+merge\b", flach):
        # Texte in Anführungszeichen (-t, -b) sind ein Wort und beginnen nicht mit „-“: kein Fehlalarm;
        # ; | & in Anführungszeichen beenden den Befehl nicht.
        if any(GH_SQUASH.match(t) for t in _befehlswoerter(flach[m.end():]) if t.startswith("-")):
            gruende.append("gh pr merge mit Squash oder Rebase – nimm --merge.")
    graphql = re.search(r"\bgraphql\b", flach) and re.search(
        r"mergePullRequest|enablePullRequestAutoMerge|mergeMethod|query=@|--input", flach)
    if API_PFAD.search(flach) or graphql or graphql_datei:
        methoden = [x.lower() for x in METHODE.findall(flach)]
        if graphql:
            methoden += [x.lower() for x in re.findall(r"mergeMethod\W{0,4}(\$?\w+)", flach)]
        if graphql_datei or "--input" in flach or "=@" in flach or not methoden or any(x != "merge" for x in methoden):
            gruende.append("Zusammenführen über die GitHub-Schnittstelle nur mit ausdrücklich merge_method=merge "
                           "(nicht squash/rebase, nicht über --input oder eine Variable).")
    for _, _, _, teile in _git_merges_auf_main(flach, ordner, w):
        opts = _optionen(_woerter(" ".join(teile)))
        if any(t in ("--squash", "--ff-only", "--ff") for t in opts) or "--no-ff" not in opts:
            gruende.append("git merge auf main nur mit --no-ff (nie --squash/--ff).")
    if not gruende:
        return None
    return ("deny", "Nach main nur mit Merge-Commit (sonst wird der Prüflauf auf main rot): " + " ".join(gruende))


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


# Seit 3.94: Das Sichern eines Arbeitszweigs ist nie live (wissen/vorschau.md) und fragt Simon nicht mehr. Frei ist nur
# diese eine ausgeschriebene Form als eigener Befehl in der Kette; alles andere behandelt die Sperre wie vorher.
PUSH_ARBEITSZWEIG = re.compile(
    r"(?:(?<=[\n;|(])|(?<=&&)|(?<=\bthen)|(?<=\bdo)|^)[ \t]*git push(?:[ ]+(?:-u|-q|-v|--set-upstream|--quiet|--verbose|--progress))*[ ]+origin"
    r"[ ]+(?:[\w./-]+:)?(?:refs/heads/)?(?:claude|dev-team)/[\w./-]+"
    r"(?:[ ]*(?:2>&1|(?:2|&)?>[ ]?/dev/null))*[ \t]*(?=$|[\n;|)]|&&)")
# Kann das Ziel eines ausgeschriebenen Push im selben Befehl umbiegen
ZIEL_GEAENDERT = re.compile(r"\bgit\b[^\n;|&]*\s(remote|config)\b|\bGIT_[A-Z_]+=|\.git/config\b")
PUSH = re.compile(r"\bgit\s+push\b([^\n;|&)\"'`]*)", re.I)
KOPIE = re.compile(r"\b(rsync|scp|sftp|lftp)\b", re.I)
PUSH_HILFE = ("Ziel von git push nicht eindeutig. Kein Fall für Simon: als eigenen Befehl mit ausgeschriebenem "
              "Arbeitszweig wiederholen – git push -u origin claude/<thema> – ohne Variable, ohne git config/remote davor.")


def _ohne_ziel(argumente):
    """`git push` ohne ausgeschriebenen Zweig (nichts, HEAD oder Variable), sonst nur harmlose Schalter."""
    woerter = [w for w in argumente.split() if w not in ("-u", "-q", "-v", "--set-upstream", "--quiet", "--verbose",
                                                         "--progress", "2>", ">/dev/null", "2>/dev/null")]
    if woerter and woerter[0] == "origin":
        woerter = woerter[1:]
    return all(w == "HEAD" or w.startswith("$") for w in woerter)


def umweg_art(befehl):
    """git push und Kopierbefehle in Fach-Ordnern: None = nur Arbeitszweige gesichert, „unklar“ (zurück an Claude)
    oder „ask“ (Simon). Das strengste gilt."""
    befehl = befehl.replace("\\\r\n", " ").replace("\\\n", " ")
    rest = PUSH_ARBEITSZWEIG.sub(" ", befehl)
    if KOPIE.search(rest):
        return "ask"
    pushes = [m.group(1) for m in PUSH.finditer(rest)]
    if any(not _ohne_ziel(a) for a in pushes):
        return "ask"
    if pushes or ZIEL_GEAENDERT.search(befehl):
        return "unklar"
    return None


def fach(befehl, ordner):
    echt = FACH_DEPLOY.search(befehl)
    umweg = umweg_art(befehl) if not echt and FACH_UMWEG.search(befehl) else None
    if not echt and not umweg:
        return None
    urteile = []
    for name, sub, ist_wurzel, erwaehnt, pruefung, skill in FAECHER:
        w = nach_oben(ordner, ist_wurzel)
        if not w and not erwaehnt.search(befehl):
            continue
        projekte = [n for n in unterordner(os.path.join(w, sub))] if w else []
        mit_satz = [n for n in projekte if hat_satz(os.path.join(w, sub, n, "arbeit", "veroeffentlichen.md"))]
        wer = auftraggeber.anderer() or "Simon"
        frage = ("%s, willst du das jetzt wirklich online stellen? (Verlangt es der Auftrag: %ss Satz als Zeile "
                 "„%s: …“ nach %s/<name>/arbeit/veroeffentlichen.md, Prüfung laufen lassen, dann erneut – Skill %s.)"
                 % (wer, wer, wer, sub, skill))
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
                urteile.append(("deny", g) if echt else ("deny", PUSH_HILFE) if umweg == "unklar" else ("ask", g + " " + frage))
            continue
        gruen = [n for n in projekte if not pruefung(w, n)]
        if echt and projekte and not gruen:
            g = "; ".join("%s/%s: %s" % (sub, n, pruefung(w, n)) for n in projekte[:3])
            urteile.append(("deny", "Ungeprüfter Stand geht nicht online (%s). Erst die Prüfung grün, dann mit Simons Satz "
                                    "veröffentlichen (Skill %s)." % (g, skill)))
        elif umweg == "unklar":
            urteile.append(("deny", PUSH_HILFE))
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
    return zusammen([dev_team(befehl, ordner), merge_sperre(befehl, ordner), merge_art_sperre(befehl, ordner),
                     rote_befunde_sperre(befehl, ordner),
                     fach(befehl, ordner)])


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
