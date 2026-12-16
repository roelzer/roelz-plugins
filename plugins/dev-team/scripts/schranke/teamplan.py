"""Test-Schranke: Teamplan und Untergrenzen der Besetzung, Pflicht zur statischen Analyse."""

import os
import re
from datetime import datetime

from .grundlagen import git, sh


RISIKO_MUSTER = re.compile(r"(passw(or)?t|password|\blogin\b|oauth|\bjwt\b|bcrypt|argon2|api[_-]?key|secret|stripe|paypal|"
                           r"payment|zahlung|\biban\b|session[_-]?(id|token)|set-cookie|access[_-]?token)", re.IGNORECASE)

# Datenwege (3.82): Bei Kundendaten verlangt ein Meilenstein, der Daten herein- oder hinausbringt, speichert, anzeigt
# oder Zugriffe regelt, eine frische Sicherheitsprüfung. Geprüft werden hinzugefügte UND gelöschte Zeilen (eine
# gelöschte Rechteprüfung ist genauso riskant). Ohne Treffer reicht der Lauf von früher im selben Auftrag.
# Lieber ein Treffer zu viel (dann läuft die Prüfung) als einer zu wenig.
DATENWEG_MUSTER = re.compile(
    r"(upload|multipart|form-?data|type=[\"']?file|\bcsv\b|to_csv|xlsx|openpyxl|\bsql|\bselect\s|insert\s+into|"
    r"update\s+\w+\s+set|delete\s+from|execute(many)?\(|\.query\(|\.raw\(|prisma|\.objects\.|sequelize|knex|"
    r"mongoose|\bfetch\(|axios|xmlhttprequest|requests\.|urllib|httpx|websocket|localstorage|sessionstorage|indexeddb|"
    r"cookie|\bopen\(|write_?(text|bytes|file)|writefile|createwritestream|\bfs\.|shutil|os\.remove|unlink|"
    r"@app\.|@router|router\.|app\.(get|post|put|patch|delete|use)\(|express|flask|fastapi|django|"
    r"req\.(body|query|params|files)|request\.(form|args|files|json|get_json|body)|\$_(get|post|files|request)|"
    r"innerhtml|outerhtml|dangerouslysetinnerhtml|v-html|\beval\(|new function|"
    r"permission|berechtig|\brolle|\brole|is_?admin|auth|token|csrf|cors|"
    r"subprocess|child_process|exec\(|spawn\()", re.IGNORECASE)


def _berichte_seit(hauptordner, seit_ts):
    """Agenten, die seit dem Zeitpunkt einen Bericht in docs/pruefberichte/ hinterlegt haben (Dateiname
    JJJJMMTT-HHMMSS-<agent>-<id>.md, vom Agenten-Log-Hook geschrieben)."""
    gelaufen = set()
    ordner = os.path.join(hauptordner, "docs", "pruefberichte")
    grenze = datetime.fromtimestamp(seit_ts).strftime("%Y%m%d-%H%M%S")
    for name in (os.listdir(ordner) if os.path.isdir(ordner) else []):
        m = re.match(r"^(\d{8}-\d{6})-([a-z-]+)-([A-Za-z0-9_-]+)\.md$", name)
        if not (m and m.group(1) >= grenze):
            continue
        # Rolle = der Teil zwischen Zeit und Kennung. Rollen mit Bindestrich (langfrist-architekt) und Kennungen
        # mit Bindestrich machen die Grenze mehrdeutig: bekannte Rollen zuerst, längste zuerst.
        mitte = name[16:-3]
        rolle = next((r for r in sorted(ROLLEN, key=len, reverse=True) if mitte.startswith(r + "-")), None)
        gelaufen.add(rolle or m.group(2).split("-")[0])
    return gelaufen


def _auftragsbeginn(hauptordner):
    """Beginn des laufenden Durchlaufs: Änderungszeit der Durchlauf-Marke .dev-team/durchlauf (bei der Startfreigabe
    angelegt, bei jedem festen Stopp gelöscht). Ohne Marke keine Lockerung; neu angelegt zählt nur, was danach lief –
    strenger, nie lockerer."""
    try:
        return os.path.getmtime(os.path.join(hauptordner, ".dev-team", "durchlauf"))
    except OSError:
        return None


ROLLEN = {"reviewer", "kritiker", "architekt", "tester", "designer", "fachpruefer", "sicherheitspruefer", "angreifer", "gastgeber",
          "produktpruefer", "entwickler", "rechercheur", "berater", "vorsitz", "auditor", "projektleiter",
          "general-purpose",
          # frühere Rollen (seit 3.69 im Agenten berater), damit alte Berichte richtig zugeordnet werden
          "langfrist-architekt", "pragmatiker", "fachexperte"}


OBERFLAECHE_ENDUNGEN = (".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte", ".xaml")


ANALYSE_JE_SPRACHE = (
    # (Erkennungsdateien, Werkzeuge, von denen mindestens eins in zusatzbefehle/meilensteinbefehle stehen soll)
    (("tsconfig.json", "package.json"), ("tsc", "eslint", "biome", "oxlint", "vue-tsc", "svelte-check")),
    (("pyproject.toml", "requirements.txt", "setup.py"), ("ruff", "mypy", "pyright", "flake8", "pylint")),
    (("composer.json",), ("phpstan", "psalm")),
    (("go.mod",), ("go vet", "golangci", "staticcheck")),
    (("Cargo.toml",), ("clippy",)),
)


def analyse_pruefen(e, wurzel, konfig):
    """Statische Analyse ohne KI ist Pflicht (Architekt, seit 3.23). Fehlt sie für eine erkannte Sprache: Warnung."""
    befehle = " ".join(str(b) for b in list((konfig or {}).get("zusatzbefehle") or [])
                       + list((konfig or {}).get("meilensteinbefehle") or [])).lower()
    for dateien, werkzeuge in ANALYSE_JE_SPRACHE:
        if any(os.path.isfile(os.path.join(wurzel, d)) for d in dateien) and not any(w in befehle for w in werkzeuge):
            e.w("Keine statische Analyse in zusatzbefehle (erwartet z. B. %s, Erkennung über %s). Der Projektleiter "
                "darf sie selbst ergänzen, das ist eine Verschärfung." % (" / ".join(werkzeuge[:3]), dateien[0]))


def teamplan_pruefen(e, wurzel, hauptordner, basis, konfig, fg):
    """Besetzung nach Bedarf, mechanisch abgesichert: Teamplan vorhanden, Untergrenzen tatsächlich gelaufen.
    Aktiv nur in einem laufenden Auftrag (.dev-team/plugin-version vorhanden)."""
    if not os.path.isfile(os.path.join(hauptordner, ".dev-team", "plugin-version")):
        return
    melde = lambda text: (e.w if fg.deckt("teamplan") else e.f)(text + fg.text("teamplan"))
    plan = os.path.join(hauptordner, "docs", "TEAMPLAN.md")
    geplant = set()
    try:
        seit = int(git(wurzel, "log", "-1", "--format=%ct", basis).strip())
    except (RuntimeError, ValueError):
        seit = None
    gelaufen = _berichte_seit(hauptordner, seit) if seit is not None else set()
    besetzung = str((konfig or {}).get("besetzung") or "bedarf").lower()
    kunde = besetzung in ("kunde", "voll") or bool((konfig or {}).get("kundendaten"))
    fach = (konfig or {}).get("profil") == "fachsoftware"
    # Weg „Leicht“ (3.49, Pilot Runde 2): Werkzeug oder kleine App ohne Teamplan, dafür genau ein frischer Reviewer.
    # Gilt nie bei Kundendaten oder Berechnungen – dort bleiben Teamplan und Untergrenzen Pflicht.
    leicht = not os.path.isfile(plan) and not (kunde or fach)
    if leicht:
        if "reviewer" in gelaufen:
            e.o("Weg Leicht (Werkzeug oder kleine App): kein Teamplan nötig, der Reviewer ist gelaufen.")
        else:
            melde("Kein Teamplan (docs/TEAMPLAN.md) und kein Reviewer: Weg Leicht braucht einen frischen `reviewer` "
                  "(Modus leicht), sonst Teamplan nach Vorlage vorlagen/teamplan.md.")
    elif not os.path.isfile(plan):
        melde("Kein Teamplan (docs/TEAMPLAN.md): Wer hat was übernommen und warum? Vorlage vorlagen/teamplan.md. "
              "Weg Leicht gilt nicht bei Kundendaten oder Berechnungen.")
    else:
        with open(plan, encoding="utf-8", errors="replace") as f:
            geplant = set(re.findall(r"`([a-z-]+)`", f.read()))
    if seit is None:
        return
    pflicht = {"reviewer": "Untergrenze: ein unabhängiges Review vor dem Merge nach main"}
    # Vorbild Promptgeflüster (3.24): Fehler entstehen bei Umbauten, nicht bei zwei Zeilen. Kleine Änderungen ohne
    # Risiko-Auslöser brauchen kein eigenes Review, Schranke und statische Analyse decken sie ab.
    zahlen = sh(["git", "diff", "--numstat", basis, "HEAD", "--", ".", ":(exclude)docs", ":(exclude)tests",
                 ":(exclude)*.md", ":(exclude)*.lock", ":(exclude)package-lock.json"], wurzel).stdout or ""
    code_zeilen = sum(int(a) + int(b) for a, b, *_ in (z.split("\t") for z in zahlen.splitlines())
                      if a.isdigit() and b.isdigit())
    if kunde:
        pflicht["sicherheitspruefer"] = "Untergrenze bei Kundendaten: Sicherheitsprüfung"
        if not os.path.isfile(os.path.join(hauptordner, "docs", "ABNAHME_PRUEFSUMMEN.txt")):
            melde("Untergrenze bei Kundendaten: verdeckte Abnahmetests fehlen (keine docs/ABNAHME_PRUEFSUMMEN.txt).")
    if fach:
        pflicht["fachpruefer"] = "Untergrenze bei Berechnungen: Fachprüfung"
    diff = sh(["git", "diff", "--unified=0", basis, "HEAD", "--", ".", ":(exclude)docs", ":(exclude)tests",
               ":(exclude)*.md", ":(exclude)*.lock", ":(exclude)package-lock.json"], wurzel).stdout or ""
    neu = "\n".join(z for z in diff.splitlines() if z.startswith(("+", "diff --git")) and not z.startswith("+++"))
    if besetzung in ("kunde", "voll") and code_zeilen >= 300:
        # Messung V1/V2 (05.12.2026): bei `kunde` liefen Architekt, Kritiker und Designer nie, obwohl
        # abschnitte/kunde-voll.md sie vorsieht – sie sind dort Untergrenze, nicht Vorschlag.
        grund = "Mindestmaß `%s` (abschnitte/kunde-voll.md, ab 300 Code-Zeilen): " % besetzung
        pflicht["architekt"] = grund + "Architekt-Entwurf"
        pflicht["kritiker"] = grund + "Planprüfung durch den Kritiker"
        dateien = re.findall(r"^diff --git a/(\S+)", neu, re.MULTILINE)
        if any(d.lower().endswith(OBERFLAECHE_ENDUNGEN) for d in dateien):
            pflicht["designer"] = grund + "Designer bei Oberfläche"
    treffer = RISIKO_MUSTER.search(neu)
    geaendert = "\n".join(z for z in diff.splitlines() if z.startswith(("+", "-")) and not z.startswith(("+++", "---")))
    if (kunde and besetzung not in ("kunde", "voll") and "sicherheitspruefer" not in gelaufen
            and not RISIKO_MUSTER.search(geaendert) and not DATENWEG_MUSTER.search(geaendert)):
        # Sparregel 3.82: Bei `kundendaten` mit Besetzung `bedarf` reicht ein Lauf je Auftrag, solange der Diff
        # (hinzugefügte und gelöschte Zeilen) keine Risiko-Auslöser oder Datenwege berührt. `kunde`/`voll` bleiben
        # streng (Prüfung je Meilenstein, abschnitte/kunde-voll.md).
        frueher = _auftragsbeginn(hauptordner)
        if frueher is not None and "sicherheitspruefer" in _berichte_seit(hauptordner, frueher):
            gelaufen = gelaufen | {"sicherheitspruefer"}
            e.o("Kundendaten: Sicherheitsprüfung lief schon in diesem Auftrag; der Diff berührt keine Risiko-Auslöser "
                "oder Datenwege, kein neuer Lauf nötig.")
    if treffer:
        pflicht.setdefault("sicherheitspruefer", "Risiko-Auslöser im Code (z. B. '%s')" % treffer.group(0))
    elif code_zeilen < 300 and len(pflicht) == 1 and not leicht:
        pflicht.pop("reviewer")
        e.o("Kleine Änderung (%d Code-Zeilen, kein Risiko-Auslöser): kein eigenes Review nötig." % code_zeilen)
    for rolle, grund in pflicht.items():
        if rolle not in gelaufen:
            melde("%s – `%s` ist seit Auftragsbeginn nicht gelaufen (kein Bericht in docs/pruefberichte/)." % (grund, rolle))
        else:
            e.o("Untergrenze erfüllt: %s ist gelaufen." % rolle)
    for rolle in sorted(geplant - gelaufen - set(pflicht)):
        if rolle in {"kritiker", "architekt", "tester", "designer", "fachpruefer", "sicherheitspruefer", "gastgeber",
                     "produktpruefer", "entwickler", "rechercheur", "berater", "auditor"}:
            e.w("Im Teamplan, aber nicht gelaufen: %s – geplant geändert? Dann in docs/TEAMPLAN.md nachtragen." % rolle)
