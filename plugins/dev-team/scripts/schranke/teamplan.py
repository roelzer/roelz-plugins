"""Test-Schranke: Teamplan und Untergrenzen der Besetzung, Pflicht zur statischen Analyse."""

import os
import re
from datetime import datetime

from .grundlagen import git, sh


RISIKO_MUSTER = re.compile(r"(passw(or)?t|password|\blogin\b|oauth|\bjwt\b|bcrypt|argon2|api[_-]?key|secret|stripe|paypal|"
                           r"payment|zahlung|\biban\b|session[_-]?(id|token)|set-cookie|access[_-]?token)", re.IGNORECASE)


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
    if not os.path.isfile(plan):
        melde("Kein Teamplan (docs/TEAMPLAN.md): Wer hat was übernommen und warum? Vorlage vorlagen/teamplan.md.")
    else:
        with open(plan, encoding="utf-8", errors="replace") as f:
            geplant = set(re.findall(r"`([a-z-]+)`", f.read()))
    try:
        seit = int(git(wurzel, "log", "-1", "--format=%ct", basis).strip())
    except (RuntimeError, ValueError):
        return
    gelaufen = _berichte_seit(hauptordner, seit)
    pflicht = {"reviewer": "Untergrenze: ein unabhängiges Review vor dem Merge nach main"}
    # Vorbild Promptgeflüster (3.24): Fehler entstehen bei Umbauten, nicht bei zwei Zeilen. Kleine Änderungen ohne
    # Risiko-Auslöser brauchen kein eigenes Review, Schranke und statische Analyse decken sie ab.
    zahlen = sh(["git", "diff", "--numstat", basis, "HEAD", "--", ".", ":(exclude)docs", ":(exclude)tests",
                 ":(exclude)*.md", ":(exclude)*.lock", ":(exclude)package-lock.json"], wurzel).stdout or ""
    code_zeilen = sum(int(a) + int(b) for a, b, *_ in (z.split("\t") for z in zahlen.splitlines())
                      if a.isdigit() and b.isdigit())
    besetzung = str((konfig or {}).get("besetzung") or "bedarf").lower()
    if besetzung in ("kunde", "voll") or (konfig or {}).get("kundendaten"):
        pflicht["sicherheitspruefer"] = "Untergrenze bei Kundendaten: Sicherheitsprüfung"
        if not os.path.isfile(os.path.join(hauptordner, "docs", "ABNAHME_PRUEFSUMMEN.txt")):
            melde("Untergrenze bei Kundendaten: verdeckte Abnahmetests fehlen (keine docs/ABNAHME_PRUEFSUMMEN.txt).")
    if (konfig or {}).get("profil") == "fachsoftware":
        pflicht["fachpruefer"] = "Untergrenze bei Berechnungen: Fachprüfung"
    diff = sh(["git", "diff", "--unified=0", basis, "HEAD", "--", ".", ":(exclude)docs", ":(exclude)tests",
               ":(exclude)*.md", ":(exclude)*.lock", ":(exclude)package-lock.json"], wurzel).stdout or ""
    neu = "\n".join(z for z in diff.splitlines() if z.startswith(("+", "diff --git")) and not z.startswith("+++"))
    treffer = RISIKO_MUSTER.search(neu)
    if treffer:
        pflicht.setdefault("sicherheitspruefer", "Risiko-Auslöser im Code (z. B. '%s')" % treffer.group(0))
    elif code_zeilen < 300 and len(pflicht) == 1:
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
