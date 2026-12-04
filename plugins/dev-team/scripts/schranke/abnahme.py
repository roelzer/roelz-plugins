"""Test-Schranke: Prüfsummen der verdeckten Abnahmetests und Abdeckung der Anforderungen/Fachregeln durch Tests."""

import ast
import importlib.util
import os
import re

from .grundlagen import PLUGIN, datei_text


def pruefsummen_pruefen(e, hauptordner, wurzel, fg, rolle="projektleiter"):
    spec = importlib.util.spec_from_file_location("abnahme_pruefsummen",
                                                  os.path.join(PLUGIN, "scripts", "abnahme_pruefsummen.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    liste_pfad = os.path.join(hauptordner, mod.DATEI)
    verdeckt_da = bool(mod.verdeckte(hauptordner))
    if not os.path.isfile(liste_pfad):
        if verdeckt_da and rolle in ("merge", "projektleiter"):
            e.f("Verdeckte Abnahmetests vorhanden, aber keine festgehaltenen Prüfsummen (%s). Erst "
                "abnahme_pruefsummen.py --schreiben und committen." % mod.DATEI)
        return []
    # Neue Einträge (Abnahmetests des nächsten Meilensteins) sind ohne Freigabe erlaubt. Ein einmal
    # versionierter Eintrag darf sich nie ändern oder verschwinden – außer mit Simons Freigabe (Vermerk in der Liste).
    fehler_liste, vermerkte = mod.liste_pruefen(hauptordner, wurzel)
    for t in fehler_liste:
        (e.w if fg.deckt("docs/ABNAHME_PRUEFSUMMEN.txt") else e.f)(t + fg.text("docs/ABNAHME_PRUEFSUMMEN.txt"))
    for zeile in vermerkte:
        e.w("Vermerkte Freigabe für einen geänderten Abnahmetest anerkannt: " + zeile)
    funde = mod.pruefen(hauptordner, wurzel, vollstaendig=(rolle == "projektleiter"))
    for t in funde:
        (e.w if fg.deckt("docs/ABNAHME_PRUEFSUMMEN.txt") else e.f)(t + (fg.text("docs/ABNAHME_PRUEFSUMMEN.txt") or
                                                                         " Abnahmetests werden nie passend gemacht."))
    if not funde:
        e.o("Abnahmetests stimmen mit den festgehaltenen Prüfsummen überein.")
    return vermerkte


TESTNAME_JS = re.compile(r"\b(?:it|test|describe|context|specify)(?:\.\w+)*\s*\(\s*(['\"`])(.*?)\1")


def _testnamen(wurzel, hauptordner):
    """Nur Namen von Tests (Funktionen/Klassen test*, Titel von it()/test()) – keine beliebigen Wörter."""
    namen = []
    for basis, unter in ((wurzel, "tests"), (wurzel, "test"), (wurzel, "e2e"), (hauptordner, ".dev-team/verdeckt")):
        for ordner, unterordner, dateien in os.walk(os.path.join(basis, unter)):
            unterordner[:] = [u for u in unterordner if u != "__pycache__"]
            for d in dateien:
                inhalt = datei_text(ordner, d) or ""
                if d.endswith((".py", ".py.verdeckt")):
                    try:
                        baum = ast.parse(inhalt)
                    except (SyntaxError, ValueError):
                        continue
                    for k in ast.walk(baum):
                        if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef)) and k.name.lower().startswith("test"):
                            namen.append(k.name)
                            doc = ast.get_docstring(k) or ""
                            namen.append(doc.split("\n")[0])
                        elif isinstance(k, ast.ClassDef) and "test" in k.name.lower():
                            namen.append(k.name)
                else:
                    namen += [m.group(2) for m in TESTNAME_JS.finditer(inhalt)]
    return "\n".join(namen)


def abdeckung_pruefen(e, wurzel, hauptordner, konfig, fg):
    """Jede Anforderung (A1 …) im Lastenheft und bei Fachsoftware jede bestätigte Fachregel (R1 …) braucht
    mindestens einen Test, der die Nummer im Namen oder Kommentar trägt."""
    texte = None
    lh = datei_text(wurzel, "docs/lastenheft.md") or ""
    anf = sorted(set(re.findall(r"^\s*(?:#{1,6}\s*|[-*|]\s*)?\**(A\d+)\**\s*[:.)|\s–-]", lh, re.M)),
                 key=lambda x: int(x[1:]))
    regeln_text = datei_text(wurzel, "fachwissen/regeln.md") or ""
    regeln = []
    if (konfig or {}).get("profil") == "fachsoftware":
        abschnitt = ""
        for zeile in regeln_text.splitlines():
            if zeile.startswith("#"):
                # Nur ein Abschnitt, der mit „Bestätigt“ beginnt, zählt – „Vorgeschlagen (… noch nicht
                # bestätigt)“ enthält das Wort auch und wurde früher fälschlich mitgezählt.
                titel = zeile.lstrip("#").strip().lower()
                abschnitt = titel if re.match(r"(bestätigt|bestaetigt)\b", titel) and "nicht" not in titel else ""
                continue
            m = re.match(r"^\s*\|?\s*([FR]\d+)\s*\|", zeile)
            if not m:
                continue
            spalten = [c.strip().lower() for c in zeile.strip().strip("|").split("|")]
            leer = len([c for c in spalten[1:2] if c]) == 0  # Vorlagenzeile ohne Regeltext
            if not leer and (abschnitt or any(c in ("bestätigt", "bestaetigt") for c in spalten)):
                regeln.append(m.group(1))
    if not anf and not regeln:
        return
    texte = _testnamen(wurzel, hauptordner)
    def vorhanden(nr):
        return re.search(r"(?<![A-Za-z0-9])%s%s(?![0-9])" % (nr[0], nr[1:]), texte, re.I) is not None
    fehlt_a = [a for a in anf if not vorhanden(a)]
    fehlt_r = [r for r in regeln if not vorhanden(r)]
    if fehlt_a:
        (e.w if fg.deckt("abdeckung") else e.f)("Anforderungen ohne Test (Nummer im Testnamen oder Kommentar): %s"
                                                % ", ".join(fehlt_a))
    else:
        e.o("Jede Anforderung (%d) hat mindestens einen Test." % len(anf))
    if fehlt_r:
        (e.w if fg.deckt("abdeckung") else e.f)("Bestätigte Fachregeln ohne automatische Prüfung: %s" % ", ".join(fehlt_r))
    elif regeln:
        e.o("Jede bestätigte Fachregel (%d) hat eine automatische Prüfung." % len(regeln))
