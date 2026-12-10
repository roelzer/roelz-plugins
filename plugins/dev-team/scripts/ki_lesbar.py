#!/usr/bin/env python3
"""KI-lesbar: Projekte so ablegen, dass eine Firmen-KI sie findet und auslesen kann.

Standard: wissen/ki-lesbar.md. Drei Aufrufe, ohne Zusatzpakete:

  python3 ki_lesbar.py --anlegen  [--ordner <projekt>]   legt fehlende Dateien aus vorlagen/ki-lesbar/ an
  python3 ki_lesbar.py --pruefen  [--ordner <projekt>]   Schranke: Exit 0 = KI-lesbar, 1 = Mängel
  python3 ki_lesbar.py --volltext [--ordner <projekt>]   llms-full.txt: alle Text-Dokumente in einer Datei
                                                         (zum Einlesen in die Dokumentensuche eines eigenen KI-Servers)
  python3 ki_lesbar.py --katalog <ordner> [<ordner> …] --ausgabe <datei.md>
                                                         Sammelverzeichnis aller Projektkarten (+ .json daneben)

Bei "ki_lesbar": true in .claude/dev-team.json steht --pruefen in zusatzbefehle, die Test-Schranke
prüft es also bei jedem Merge.
"""

import argparse
import datetime
import json
import os
import re
import sys

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
VORLAGEN = os.path.join(PLUGIN, "vorlagen", "ki-lesbar")
DATEIEN = {"AGENTS.md": "AGENTS.md", "llms.txt": "llms.txt", "docs/ki/projekt.json": "projekt.json"}
KARTE = "docs/ki/projekt.json"
SCHEMA = "ki-projektkarte/1"
PFLICHT = ("name", "kurzbeschreibung", "zweck", "status", "stand", "dokumente")
STATUS = ("entwurf", "in arbeit", "im einsatz", "abgelöst")
ARTEN = ("rest", "export", "mcp", "datei")
PLATZHALTER = re.compile(r"<<[^<>\n]*>>")  # Vorlagen-Platzhalter <<…>>, nicht C++ "a << b"
VOLLTEXT = "llms-full.txt"
TEXTARTEN = (".md", ".txt", ".json", ".yaml", ".yml", ".csv", ".html", ".htm", ".rst", ".adoc", ".xml", ".toml")
LINK = re.compile(r"\]\(([^)\s]+)\)")


def anlegen(wurzel):
    for ziel, quelle in DATEIEN.items():
        pfad = os.path.join(wurzel, ziel)
        if os.path.exists(pfad):
            print("VORHANDEN: %s" % ziel)
            continue
        os.makedirs(os.path.dirname(pfad) or wurzel, exist_ok=True)
        with open(os.path.join(VORLAGEN, quelle), encoding="utf-8") as f:
            inhalt = f.read()
        with open(pfad, "w", encoding="utf-8") as f:
            f.write(inhalt)
        print("ANGELEGT: %s" % ziel)
    print("Nächster Schritt: Platzhalter <<…>> ausfüllen, dann --pruefen.")
    return 0


def _platzhalter(wert, pfad, maengel):
    if isinstance(wert, str) and PLATZHALTER.search(wert):
        maengel.append("%s: Platzhalter nicht ausgefüllt (%s)" % (pfad, wert[:60]))
    elif isinstance(wert, list):
        for i, w in enumerate(wert):
            _platzhalter(w, "%s[%d]" % (pfad, i), maengel)
    elif isinstance(wert, dict):
        for k, w in wert.items():
            if not k.startswith("_"):
                _platzhalter(w, "%s.%s" % (pfad, k), maengel)


def _lokal(ziel):
    return not re.match(r"^[a-z][a-z0-9+.-]*:", ziel, re.I) and not ziel.startswith("#")


def _lies_text(pfad):
    with open(pfad, "rb") as f:
        roh = f.read()
    try:
        return roh.decode("utf-8-sig"), None
    except UnicodeDecodeError:
        return None, "nicht in UTF-8 gespeichert – als UTF-8 speichern"


def lies_karte(wurzel):
    with open(os.path.join(wurzel, KARTE), encoding="utf-8-sig") as f:
        return json.load(f)


def pruefen(wurzel):
    maengel = []
    for ziel in DATEIEN:
        if not os.path.isfile(os.path.join(wurzel, ziel)):
            maengel.append("%s fehlt (anlegen: ki_lesbar.py --anlegen)" % ziel)
    if os.path.isfile(os.path.join(wurzel, KARTE)):
        try:
            karte = lies_karte(wurzel)
        except ValueError as e:  # auch UnicodeDecodeError
            karte = None
            maengel.append("%s ist kein gültiges JSON: %s" % (KARTE, e))
        if isinstance(karte, dict):
            if karte.get("schema") != SCHEMA:
                maengel.append("%s: schema muss \"%s\" sein" % (KARTE, SCHEMA))
            for k in PFLICHT:
                if not karte.get(k):
                    maengel.append("%s: Pflichtfeld %s fehlt oder ist leer" % (KARTE, k))
            if karte.get("status") and karte["status"] not in STATUS:
                maengel.append("%s: status muss eins von %s sein" % (KARTE, ", ".join(STATUS)))
            stand = str(karte.get("stand") or "")
            if stand and not PLATZHALTER.search(stand):
                try:
                    datetime.datetime.strptime(stand, "%Y-%m-%d")
                except ValueError:
                    maengel.append("%s: stand als gültiges Datum JJJJ-MM-TT angeben" % KARTE)
            _platzhalter(karte, "projekt.json", maengel)
            dokumente = karte.get("dokumente") or []
            if not isinstance(dokumente, list):
                maengel.append("%s: dokumente muss eine Liste von Pfaden sein" % KARTE)
                dokumente = []
            schnitt = karte.get("schnittstellen") or []
            if not isinstance(schnitt, list):
                maengel.append("%s: schnittstellen muss eine Liste sein" % KARTE)
                schnitt = []
            for d in dokumente:
                pfad = os.path.join(wurzel, str(d))
                if not os.path.exists(pfad):
                    maengel.append("%s: Dokument %s gibt es nicht" % (KARTE, d))
                elif os.path.isdir(pfad):
                    continue  # Ordner: die Dateien darin stehen einzeln in llms.txt
                elif _textquelle(wurzel, d) is None:
                    maengel.append("%s: %s ist kein Textformat – Inhalt zusätzlich als Markdown daneben ablegen "
                                   "(%s.md), sonst liest die Dokumentensuche ihn schlecht" % (KARTE, d, os.path.splitext(str(d))[0]))
                elif _lies_text(os.path.join(wurzel, _textquelle(wurzel, d)))[1]:
                    maengel.append("%s: %s ist nicht in UTF-8 gespeichert – als UTF-8 speichern" % (KARTE, _textquelle(wurzel, d)))
            for i, s in enumerate(schnitt):
                ort = "%s: schnittstellen[%d]" % (KARTE, i)
                if not isinstance(s, dict) or s.get("art") not in ARTEN:
                    maengel.append("%s: art muss eins von %s sein" % (ort, ", ".join(ARTEN)))
                    continue
                if not s.get("beschreibung"):
                    maengel.append("%s: beschreibung fehlt" % ort)
                if s.get("nur_lesen") is not True and not s.get("schreiben_begruendung"):
                    maengel.append("%s: nur_lesen: true setzen oder schreiben_begruendung angeben" % ort)
                datei = s.get("beschreibung_datei")
                if s["art"] in ("rest", "mcp") and not datei:
                    maengel.append("%s: beschreibung_datei fehlt (OpenAPI bzw. Werkzeugliste)" % ort)
                if datei and not os.path.exists(os.path.join(wurzel, str(datei))):
                    maengel.append("%s: beschreibung_datei %s gibt es nicht" % (ort, datei))
        elif karte is not None:
            maengel.append("%s: muss ein JSON-Objekt sein" % KARTE)
    for ziel in ("AGENTS.md", "llms.txt"):
        pfad = os.path.join(wurzel, ziel)
        if os.path.isfile(pfad):
            text, fehler = _lies_text(pfad)
            if fehler:
                maengel.append("%s: %s" % (ziel, fehler))
                continue
            if PLATZHALTER.search(text):
                maengel.append("%s: Platzhalter <<…>> nicht ausgefüllt" % ziel)
            if ziel == "llms.txt":
                if not text.startswith("# "):
                    maengel.append("llms.txt: muss mit einer Überschrift \"# <Projektname>\" beginnen")
                links = [l.split("#")[0] for l in LINK.findall(text) if _lokal(l)]
                if KARTE not in links:
                    maengel.append("llms.txt: verlinkt die Projektkarte %s nicht" % KARTE)
                for l in links:
                    if l and not os.path.exists(os.path.join(wurzel, l)):
                        maengel.append("llms.txt: Link %s zeigt ins Leere" % l)
    volltext = os.path.join(wurzel, VOLLTEXT)
    if os.path.isfile(volltext):
        try:
            frisch = volltext_bauen(wurzel)
        except (OSError, ValueError, AttributeError):
            frisch = None  # Mangel an der Karte ist schon gemeldet
        alt = (_lies_text(volltext)[0] or "").replace("\r\n", "\n")
        if frisch is not None and alt != frisch:
            maengel.append("%s ist veraltet – neu erzeugen: ki_lesbar.py --volltext" % VOLLTEXT)
    if maengel:
        print("NICHT KI-LESBAR (%d Mängel):" % len(maengel))
        for m in maengel:
            print("- " + m)
        return 1
    print("KI-LESBAR: AGENTS.md, llms.txt und Projektkarte vollständig.")
    return 0


def _projektordner(ordner):
    if os.path.isfile(os.path.join(ordner, KARTE)):
        return [ordner]
    funde = []
    for n in sorted(os.listdir(ordner)):
        p = os.path.join(ordner, n)
        if os.path.isdir(p) and os.path.isfile(os.path.join(p, KARTE)):
            funde.append(p)
    return funde


def katalog(ordner_liste, ausgabe):
    eintraege, fehler = [], []
    for o in ordner_liste:
        for p in _projektordner(os.path.abspath(o)):
            try:
                k = lies_karte(p)
            except (ValueError, UnicodeDecodeError):
                k = None
            if not isinstance(k, dict):
                fehler.append(p)
                continue
            k = {a: b for a, b in k.items() if not a.startswith("_")}
            k["ordner"] = os.path.relpath(p, os.path.dirname(os.path.abspath(ausgabe))).replace(os.sep, "/")
            eintraege.append(k)
    eintraege.sort(key=lambda k: str(k.get("name", "")).lower())
    zeilen = ["# Projektverzeichnis", "",
              "> Alle Projekte mit Projektkarte. Je Projekt: Zweck, Status und wo die Einzelheiten stehen.", ""]
    for k in eintraege:
        zeilen.append("## %s" % k.get("name", os.path.basename(k["ordner"])))
        zeilen.append("- %s" % k.get("kurzbeschreibung", ""))
        zeilen.append("- Status: %s, Stand %s, Fachgebiet: %s" % (k.get("status", "?"), k.get("stand", "?"),
                                                                   k.get("fachgebiet", "–")))
        arten = sorted({s.get("art") for s in k.get("schnittstellen") or [] if isinstance(s, dict)})
        if arten:
            zeilen.append("- Schnittstellen: %s" % ", ".join(arten))
        zeilen.append("- [Projektkarte](%s/%s), [Übersicht](%s/llms.txt)" % (k["ordner"], KARTE, k["ordner"]))
        zeilen.append("")
    with open(ausgabe, "w", encoding="utf-8") as f:
        f.write("\n".join(zeilen))
    json_pfad = os.path.splitext(ausgabe)[0] + ".json"
    with open(json_pfad, "w", encoding="utf-8") as f:
        json.dump({"schema": "ki-projektverzeichnis/1", "projekte": eintraege}, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("KATALOG: %d Projekte → %s und %s" % (len(eintraege), ausgabe, json_pfad))
    for p in fehler:
        print("WARNUNG: Projektkarte unlesbar in %s" % p)
    return 0 if eintraege else 1


def _textquelle(wurzel, d):
    """Pfad (relativ) der Textfassung eines Dokuments: es selbst, bei PDF/Word die .md/.txt daneben, sonst None."""
    d = str(d)
    if d.lower().endswith(TEXTARTEN):
        return d
    for e in (".md", ".txt"):
        neben = os.path.splitext(d)[0] + e
        if os.path.isfile(os.path.join(wurzel, neben)):
            return neben
    return None


def volltext_bauen(wurzel):
    """Alle Text-Dokumente der Projektkarte in einer Datei, je Datei mit Überschrift und Pfad."""
    karte = lies_karte(wurzel)
    teile = ["# %s – Volltext" % karte.get("name", ""), "",
             "> %s" % karte.get("kurzbeschreibung", ""), "",
             "Alle Dokumente dieses Projekts in einer Datei, erzeugt mit ki_lesbar.py --volltext. "
             "Nicht von Hand ändern.", ""]
    gesehen = set()
    for d in karte.get("dokumente") or []:
        quelle = _textquelle(wurzel, d)
        if not quelle or quelle == VOLLTEXT or quelle in gesehen or not os.path.isfile(os.path.join(wurzel, quelle)):
            continue
        gesehen.add(quelle)
        text, fehler = _lies_text(os.path.join(wurzel, quelle))
        if fehler:
            raise ValueError("%s %s" % (quelle, fehler))
        teile += ["", "---", "", "## Datei: %s" % quelle, "", text.strip().replace("\r\n", "\n"), ""]
    return "\n".join(teile).rstrip() + "\n"


def volltext(wurzel):
    try:
        inhalt = volltext_bauen(wurzel)
    except (OSError, ValueError, AttributeError) as e:
        print("FEHLER: Volltext nicht erzeugt – %s. Projektkarte und Dokumente mit --pruefen ansehen." % e)
        return 1
    with open(os.path.join(wurzel, VOLLTEXT), "w", encoding="utf-8", newline="\n") as f:
        f.write(inhalt)
    print("GESCHRIEBEN: %s (%d Zeichen). Ab jetzt prüft --pruefen, dass sie aktuell bleibt." % (VOLLTEXT, len(inhalt)))
    return 0


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = a.add_mutually_exclusive_group(required=True)
    g.add_argument("--anlegen", action="store_true")
    g.add_argument("--pruefen", action="store_true")
    g.add_argument("--katalog", nargs="+", metavar="ORDNER")
    g.add_argument("--volltext", action="store_true")
    a.add_argument("--ordner", default=".")
    a.add_argument("--ausgabe", default="PROJEKTE.md")
    arg = a.parse_args()
    if arg.anlegen:
        return anlegen(os.path.abspath(arg.ordner))
    if arg.pruefen:
        return pruefen(os.path.abspath(arg.ordner))
    if arg.volltext:
        return volltext(os.path.abspath(arg.ordner))
    return katalog(arg.katalog, arg.ausgabe)


if __name__ == "__main__":
    sys.exit(main())
