"""Test-Schranke: Teamplan und Untergrenzen der Besetzung, Pflicht zur statischen Analyse."""

import os
import re
from datetime import datetime

from .grundlagen import git, sh


RISIKO_MUSTER = re.compile(r"(passw(or)?t|password|\blogin\b|oauth|\bjwt\b|bcrypt|argon2|api[_-]?key|secret|stripe|paypal|"
                           r"payment|zahlung|\biban\b|session[_-]?(id|token)|set-cookie|access[_-]?token)", re.IGNORECASE)


# Weg „Werkzeug“ (3.60, Benchmark 05.12.2026: kleines Werkzeug ohne Agent gleich gut, ein Fünftel der Kosten):
# kleinstes Werkzeug ohne Oberfläche und ohne Risiko-Auslöser – kein Reviewer, dafür eigene Tests (Selbstprüf-Liste).
OBERFLAECHE_ENDUNGEN = (".html", ".htm", ".css", ".scss", ".jsx", ".tsx", ".vue", ".svelte")
OBERFLAECHE_MUSTER = re.compile(r"(tkinter|pyqt|pyside|streamlit|gradio|\bflask\b|fastapi|django|http\.server|express\(|"
                                r"\bdocument\.|\bwindow\.|<html)", re.IGNORECASE)
NETZ_MUSTER = re.compile(r"(\brequests\.|urllib|http\.client|httpx|aiohttp|\bfetch\(|axios|\bsocket\.|\bcurl\b|\bwget\b)",
                         re.IGNORECASE)
GELD_MUSTER = re.compile(r"(€|\beur\b|\beuro|\bpreis|\bbetrag|rabatt|\bmwst|\bbrutto|\bnetto|\brechnung|\bzins)", re.IGNORECASE)
LIEST_MUSTER = re.compile(r"(\bopen\(|read_csv|\bcsv\.|read_text|sys\.stdin|sys\.argv|argparse|\binput\(|readfile|"
                          r"\bfs\.|process\.argv)", re.IGNORECASE)
KODIERUNG_MUSTER = re.compile(r"(cp1252|windows-?1252|latin-?1|iso-?8859)", re.IGNORECASE)
TESTDATEI = re.compile(r"(^|/)(tests?|__tests__|spec)/|(^|/)test_[^/]*$|_test\.[a-z]+$|\.(test|spec)\.[a-z]+$", re.IGNORECASE)


CODE_OHNE = [".", ":(exclude)docs", ":(exclude)tests", ":(exclude)*.md", ":(exclude)*.lock", ":(exclude)package-lock.json"]


def _code_aenderung(wurzel, basis):
    """(geänderte Code-Zeilen ohne Doku und Tests, neue Code-Zeilen als Text) seit der Basis."""
    zahlen = sh(["git", "diff", "--numstat", basis, "HEAD", "--"] + CODE_OHNE, wurzel).stdout or ""
    code_zeilen = sum(int(a) + int(b) for a, b, *_ in (z.split("\t") for z in zahlen.splitlines())
                      if a.isdigit() and b.isdigit())
    diff = sh(["git", "diff", "--unified=0", basis, "HEAD", "--"] + CODE_OHNE, wurzel).stdout or ""
    neu = "\n".join(z for z in diff.splitlines() if z.startswith(("+", "diff --git")) and not z.startswith("+++"))
    return code_zeilen, neu


def weg_werkzeug(wurzel, basis, code_zeilen, neu):
    """Darf der Auftrag ohne Reviewer laufen (Weg Werkzeug)? -> (True, Beschreibung) oder (False, Grund)."""
    namen = [n for n in (sh(["git", "diff", "--name-only", basis, "HEAD"], wurzel).stdout or "").splitlines() if n]
    tests = [n for n in namen if TESTDATEI.search(n)]
    code = [n for n in namen if n not in tests and not n.startswith("docs/") and not n.lower().endswith(".md")]
    ui = [n for n in code if n.lower().endswith(OBERFLAECHE_ENDUNGEN)]
    risiko = RISIKO_MUSTER.search(neu)
    for bedingung, grund in ((risiko, "Risiko-Auslöser im Code ('%s')" % (risiko.group(0) if risiko else "")),
                             (ui, "Oberfläche (%s)" % ", ".join(ui[:2])),
                             (OBERFLAECHE_MUSTER.search(neu), "Oberfläche oder Server im Code"),
                             (NETZ_MUSTER.search(neu), "Netzzugriff (Fremddaten aus dem Netz)"),
                             (GELD_MUSTER.search(neu), "Geld oder Fachwerte im Code"),
                             (code_zeilen >= 300, "zu groß (%d Code-Zeilen)" % code_zeilen),
                             (not code, "kein Code geändert"),
                             (not tests, "keine Tests für die Kernlogik")):
        if bedingung:
            return False, grund
    testtext = sh(["git", "diff", basis, "HEAD", "--"] + tests, wurzel).stdout or ""
    if LIEST_MUSTER.search(neu) and not KODIERUNG_MUSTER.search(testtext):
        return False, ("liest Dateien oder Eingaben, aber kein Test zur Zeichenkodierung (Excel-CSV in Windows-1252, "
                       "Selbstprüf-Liste in skills/auftrag/abschnitte/werkzeug.md)")
    return True, "%d Code-Zeilen, Tests in %s" % (code_zeilen, ", ".join(tests[:2]))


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


ROLLEN = {"reviewer", "kritiker", "architekt", "tester", "designer", "fachpruefer", "sicherheitspruefer", "angreifer", "gastgeber",
          "produktpruefer", "entwickler", "rechercheur", "langfrist-architekt", "auditor", "pragmatiker", "projektleiter",
          "general-purpose"}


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
    werkzeug = False
    code_zeilen, neu = _code_aenderung(wurzel, basis)
    if leicht:
        werkzeug, grund = weg_werkzeug(wurzel, basis, code_zeilen, neu)
        if "reviewer" in gelaufen:
            e.o("Weg Leicht (Werkzeug oder kleine App): kein Teamplan nötig, der Reviewer ist gelaufen.")
        elif werkzeug:
            e.o("Weg Werkzeug (ohne Oberfläche, ohne Risiko-Auslöser): kein Agent nötig – %s." % grund)
        else:
            melde("Kein Teamplan (docs/TEAMPLAN.md) und kein Reviewer: Weg Leicht braucht einen frischen `reviewer` "
                  "(Modus leicht), sonst Teamplan nach Vorlage vorlagen/teamplan.md. Weg Werkzeug (ohne Agent) gilt "
                  "nicht: %s." % grund)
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
    if kunde:
        pflicht["sicherheitspruefer"] = "Untergrenze bei Kundendaten: Sicherheitsprüfung"
        if not os.path.isfile(os.path.join(hauptordner, "docs", "ABNAHME_PRUEFSUMMEN.txt")):
            melde("Untergrenze bei Kundendaten: verdeckte Abnahmetests fehlen (keine docs/ABNAHME_PRUEFSUMMEN.txt).")
    if fach:
        pflicht["fachpruefer"] = "Untergrenze bei Berechnungen: Fachprüfung"
    treffer = RISIKO_MUSTER.search(neu)
    if treffer:
        pflicht.setdefault("sicherheitspruefer", "Risiko-Auslöser im Code (z. B. '%s')" % treffer.group(0))
    elif werkzeug:
        pflicht.pop("reviewer")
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
                     "produktpruefer", "entwickler", "rechercheur", "langfrist-architekt", "auditor", "pragmatiker"}:
            e.w("Im Teamplan, aber nicht gelaufen: %s – geplant geändert? Dann in docs/TEAMPLAN.md nachtragen." % rolle)
