#!/usr/bin/env python3
"""Regelkreis „richtiges Maß“: urteilt aus den eingefrorenen Messläufen, ob das Dev-Team zu wenig prüft,
zu viel Aufwand treibt oder passt. Regeln: plugins/dev-team/evals/REGELKREIS.md.

Liest nur vorhandene Läufe (vergleich/laeufe und pruefstein/laeufe: meta.json + abnahme.json), kostet nichts.

  python3 pilot-auswertung/regelkreis.py --version 3.69                # Dev-Team 3.69 gegen „ohne Plugin + Prüf-Prompt“
  python3 pilot-auswertung/regelkreis.py --version 3.69 --gegen 3.68   # zwei Dev-Team-Stände (auch: mit/ohne eine Regel)
"""
import argparse
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLEN = [os.path.join(HIER, "vergleich", "laeufe"), os.path.join(HIER, "pruefstein", "laeufe")]

MIN_LAEUFE = 3          # weniger Läufe je Seite: kein Urteil
TOLERANZ_GLEICH = 0.10  # Kostenziel, wenn beide Seiten fehlerfrei sind: höchstens 10 % teurer
TOLERANZ_SCHUTZ = 0.50  # verhindert das Team schwere Fehler, darf es bis 50 % mehr kosten
REIHENFOLGE = ["zu wenig Prüfung", "zu viel Aufwand", "zu wenig Läufe", "passt"]


def dev_version(meta):
    for p in meta.get("plugins") or []:
        if p.get("name") == "dev-team":
            return p.get("version") or ""
    return ""


def passt_version(version, praefix):
    # Messvarianten mit „+“ (z. B. 3.70.0+ohne-geld) zählen nur, wenn sie genau so genannt werden.
    if "+" in version and "+" not in praefix:
        return False
    return version == praefix or version.startswith(praefix + ".")


def laeufe(quellen=QUELLEN):
    """[(aufgabe, arm, version, kosten, schwer)] aller bewerteten Läufe; schwer = Anzahl schwerer Fehler."""
    erg = []
    for basis in quellen:
        if not os.path.isdir(basis):
            continue
        for aufgabe in sorted(os.listdir(basis)):
            pa = os.path.join(basis, aufgabe)
            if not os.path.isdir(pa):
                continue
            for arm in sorted(os.listdir(pa)):
                if not os.path.isdir(os.path.join(pa, arm)):
                    continue  # z. B. Rohdaten unter laeufe/roh/
                for lauf in sorted(os.listdir(os.path.join(pa, arm))):
                    o = os.path.join(pa, arm, lauf)
                    m, ab = os.path.join(o, "meta.json"), os.path.join(o, "abnahme.json")
                    if not (os.path.exists(m) and os.path.exists(ab)):
                        continue
                    meta = json.load(open(m, encoding="utf-8"))
                    w = json.load(open(ab, encoding="utf-8"))["wertung"]
                    erg.append((aufgabe, arm, dev_version(meta), meta.get("kosten_usd"), int(w["schwer"])))
    return erg


def kennzahlen(gruppe):
    kosten = [k for k in (g[3] for g in gruppe) if k is not None]
    return {"n": len(gruppe),
            "fehlerquote": (sum(1 for g in gruppe if g[4] > 0) / len(gruppe)) if gruppe else 0.0,
            "kosten": (sum(kosten) / len(kosten)) if kosten and len(kosten) == len(gruppe) else None}


def urteil(team, basis):
    """Urteil für eine Aufgabe aus den Kennzahlen von Team und Vergleich."""
    if team["n"] < MIN_LAEUFE or basis["n"] < MIN_LAEUFE:
        return "zu wenig Läufe", "unter %d Läufen je Seite" % MIN_LAEUFE
    if team["fehlerquote"] > 0:
        if team["fehlerquote"] > basis["fehlerquote"]:
            return "zu wenig Prüfung", "mehr Läufe mit schwerem Fehler als der Vergleich"
        return "zu wenig Prüfung", "schwerer Fehler kommt durch (Ziel: keiner)"
    if team["kosten"] is None or not basis["kosten"]:
        return "zu wenig Läufe", "Kosten fehlen in mindestens einem Lauf"
    toleranz = TOLERANZ_SCHUTZ if team["fehlerquote"] < basis["fehlerquote"] else TOLERANZ_GLEICH
    mehr = round(team["kosten"] / basis["kosten"] - 1, 4)
    if mehr > toleranz:
        return "zu viel Aufwand", "%+.0f %% Kosten bei erlaubten %+.0f %%" % (mehr * 100, toleranz * 100)
    schutz = ", verhindert schwere Fehler" if toleranz == TOLERANZ_SCHUTZ else ""
    return "passt", "%+.0f %% Kosten, keine schweren Fehler%s" % (mehr * 100, schutz)


def auswerten(alle, version, gegen=None):
    """Je Aufgabe, auf der der Team-Stand gemessen wurde: Kennzahlen beider Seiten und Urteil."""
    zeilen = []
    aufgaben = sorted({a for a, arm, v, _, _ in alle if arm == "devteam" and passt_version(v, version)})
    for a in aufgaben:
        team = [x for x in alle if x[0] == a and x[1] == "devteam" and passt_version(x[2], version)]
        if gegen:
            basis = [x for x in alle if x[0] == a and x[1] == "devteam" and passt_version(x[2], gegen)]
        else:
            basis = [x for x in alle if x[0] == a and x[1] == "pruef"]
        kt, kb = kennzahlen(team), kennzahlen(basis)
        u, grund = urteil(kt, kb)
        zeilen.append({"aufgabe": a, "team": kt, "vergleich": kb, "urteil": u, "grund": grund})
    return zeilen


def gesamt(zeilen):
    if not zeilen:
        return "zu wenig Läufe"
    return min((z["urteil"] for z in zeilen), key=REIHENFOLGE.index)


def text(zeilen, version, gegen):
    vg = ("Dev-Team " + gegen) if gegen else "ohne Plugin + Prüf-Prompt"
    def k(x):
        return "–" if x is None else "%.2f $" % x
    z = ["Regelkreis: Dev-Team %s gegen %s" % (version, vg), "",
         "| Aufgabe | Läufe | schwere Fehler (Läufe) | Kosten je Lauf | Urteil |", "|---|---|---|---|---|"]
    for r in zeilen:
        t, b = r["team"], r["vergleich"]
        z.append("| %s | %d / %d | %.0f %% / %.0f %% | %s / %s | %s (%s) |" % (
            r["aufgabe"], t["n"], b["n"], t["fehlerquote"] * 100, b["fehlerquote"] * 100,
            k(t["kosten"]), k(b["kosten"]), r["urteil"], r["grund"]))
    z += ["", "Gesamt: " + gesamt(zeilen)]
    return "\n".join(z)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", required=True, help="Dev-Team-Stand, z. B. 3.69 oder 3.69.0")
    p.add_argument("--gegen", help="anderer Dev-Team-Stand als Vergleich statt Prüf-Prompt")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    zeilen = auswerten(laeufe(), a.version, a.gegen)
    if a.json:
        print(json.dumps({"zeilen": zeilen, "gesamt": gesamt(zeilen)}, ensure_ascii=False, indent=1))
    else:
        print(text(zeilen, a.version, a.gegen))
    return 0 if zeilen else 1


if __name__ == "__main__":
    sys.exit(main())
