#!/usr/bin/env python3
"""Lizenzprüfung: jedes Plugin hat eine Lizenzangabe, keine fremde Datei ohne Lizenzhinweis. Ohne Netz.

1. Jedes `plugins/<name>/.claude-plugin/plugin.json` hat ein nicht leeres Feld `license`.
2. Fremde Dateien brauchen einen Lizenzhinweis. Als fremd gilt eine getrackte Datei,
   - deren Inhalt einen Urheber-Vermerk trägt (`©`, `Copyright (c) 2024`, `SPDX-License-Identifier`), oder
   - die eine Schrift (.woff/.woff2/.ttf/.otf), eine minimierte Bibliothek (*.min.js/*.min.css) oder in einem
     Ordner `vendor/` ist.
   Lizenzhinweis heißt: im Kopf der Datei (erste 30 Zeilen) steht „License“/„Lizenz“/SPDX, die Datei trägt einen
   `@license`-Block (gebündelte Bibliotheken), oder im selben Ordner – in einem vendor/-Baum auch darüber bis
   vendor/ – liegt eine Lizenzdatei (LICENSE*, LIZENZ*, OFL*, COPYING*, NOTICE*, QUELLEN.md).
3. Ausnahmen nur mit Grund in AUSNAHMEN (z. B. eine Datei, die einen Vermerk nur als Regeltext erwähnt).

Aufruf: python3 .github/scripts/lizenzen.py   Exit 0 = in Ordnung, Exit 1 = Befund.
"""
import glob
import json
import os
import re
import subprocess
import sys

VERMERK = re.compile(r"©|\bcopyright\s+(?:\(c\)\s*)?(?:19|20)\d\d|SPDX-License-Identifier", re.IGNORECASE)
KOPF_HINWEIS = re.compile(r"licen[cs]e|lizenz|SPDX-License-Identifier", re.IGNORECASE)
FREMD_PFAD = re.compile(r"\.(?:woff2?|ttf|otf)$|\.min\.(?:js|css)$|(?:^|/)vendor/", re.IGNORECASE)
LIZENZDATEI = re.compile(r"^(?:LICEN[CS]E|LIZENZ|OFL|COPYING|NOTICE)[^/]*$|^QUELLEN\.md$", re.IGNORECASE)

# Pfad → Grund
AUSNAHMEN = {
    "plugins/dev-team/fach/website/wissen/recht.md": "nennt den Pflichtvermerk „© OpenStreetMap-Mitwirkende“ nur als Regel, keine fremde Datei",
    ".github/scripts/lizenzen.py": "diese Datei (Muster)",
    ".github/scripts/test_lizenzen.py": "Testfälle dieser Prüfung",
}


def lizenzangaben(wurzel="."):
    fehler = []
    for p in sorted(glob.glob(os.path.join(wurzel, "plugins", "*", ".claude-plugin", "plugin.json"))):
        try:
            lizenz = json.load(open(p, encoding="utf-8")).get("license")
        except (OSError, ValueError) as e:
            fehler.append("%s: nicht lesbar (%s)" % (p, e))
            continue
        if not isinstance(lizenz, str) or not lizenz.strip():
            fehler.append("%s: Feld \"license\" fehlt (jedes Plugin braucht eine Lizenzangabe)" % os.path.relpath(p, wurzel))
    return fehler


def fremd(pfad, roh):
    if FREMD_PFAD.search(pfad):
        return True
    return b"\0" not in roh[:8192] and bool(VERMERK.search(roh.decode("utf-8", "replace")))


def ordner_mit_lizenz(pfad):
    """Eigener Ordner; in einem vendor/-Baum auch die Ordner darüber bis einschließlich vendor/."""
    ordner = os.path.dirname(pfad)
    yield ordner
    teile = ordner.split("/")
    if "vendor" in teile:
        grenze = len(teile) - teile[::-1].index("vendor")
        for n in range(len(teile) - 1, grenze - 1, -1):
            yield "/".join(teile[:n])


def hat_hinweis(pfad, roh, alle):
    if b"\0" not in roh[:8192]:
        text = roh.decode("utf-8", "replace")
        if KOPF_HINWEIS.search("\n".join(text.splitlines()[:30])) or "@license" in text:
            return True  # Hinweis im Kopf oder als @license-Block (so übernehmen Bündler fremde Lizenzen)
    ordner = set(ordner_mit_lizenz(pfad))
    return any(os.path.dirname(a) in ordner and LIZENZDATEI.match(os.path.basename(a)) for a in alle)


def fremde_ohne_hinweis(dateien, lesen=None):
    lesen = lesen or (lambda p: open(p, "rb").read())
    befunde = []
    for pfad in dateien:
        if pfad in AUSNAHMEN or LIZENZDATEI.match(os.path.basename(pfad)):
            continue
        try:
            roh = lesen(pfad)
        except OSError:
            continue
        if fremd(pfad, roh) and not hat_hinweis(pfad, roh, dateien):
            befunde.append("%s: fremde Datei (Urheber-Vermerk, Schrift oder Bibliothek) ohne Lizenzhinweis – "
                           "Lizenztext daneben legen (z. B. LIZENZEN.md) oder Datei entfernen" % pfad)
    return befunde


def main():
    dateien = [d for d in subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True,
                                         check=True).stdout.split("\0") if d]
    befunde = lizenzangaben() + fremde_ohne_hinweis(dateien)
    for b in befunde:
        print("BEFUND: " + b)
    if befunde:
        return 1
    print("Lizenzprüfung: alle Plugins mit Lizenzangabe, keine fremde Datei ohne Lizenzhinweis (%d Dateien, %d Ausnahmen mit Grund)."
          % (len(dateien), len(AUSNAHMEN)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
