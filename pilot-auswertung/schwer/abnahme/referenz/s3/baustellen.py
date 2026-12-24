#!/usr/bin/env python3
"""Referenzlösung s3, geschrieben nur nach dem Auftragstext (vor dem Lesen der Abnahme)."""
import datetime as dt
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

import openpyxl
from openpyxl.utils.datetime import from_excel

SPALTEN = ["datum", "baustelle", "art", "beschreibung", "menge", "einzelpreis", "gesamt"]
SUMME = re.compile(r"^(zwischen|gesamt|monats|end|teil)?-?summen?\b|^gesamt\b(?=\W*$|\s+(januar|februar|märz|april|mai|juni|juli|"
                   r"august|september|oktober|november|dezember|\d))", re.I)


class Abbruch(Exception):
    pass


def leer(v):
    return v is None or (isinstance(v, str) and not v.strip())


def kopfname(v):
    return re.sub(r"\(.*?\)|€|:", "", str(v)).strip().casefold() if v is not None else ""


def zahl(v, wo):
    if isinstance(v, bool) or isinstance(v, (dt.date, dt.time)):
        raise Abbruch(wo + ": keine Zahl")
    if isinstance(v, (int, float)):
        return Decimal("%.15g" % v)
    s = re.sub(r"\s|€|EUR|h$|Std\.?$", "", str(v)).replace("−", "-")
    if s.endswith("-"):
        s = "-" + s[:-1]
    if re.fullmatch(r"[+-]?\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "")
    if not re.fullmatch(r"[+-]?\d+(,\d+)?", s):
        raise Abbruch("%s: „%s“ ist keine Zahl" % (wo, v))
    return Decimal(s.replace(",", "."))


def datum(v, wo):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
        return from_excel(v).date()
    m = re.fullmatch(r"\s*(\d{1,2})\.\s?(\d{1,2})\.\s?(\d{4}|\d{2})\s*", str(v))
    try:
        t, mo, j = (int(x) for x in m.groups())
        return dt.date(j + 2000 if j < 100 else j, mo, t)
    except (AttributeError, ValueError):
        raise Abbruch("%s: „%s“ ist kein gültiges Datum" % (wo, v))


def lies_blatt(werte, formeln):
    """Liefert die Buchungen eines Blatts; None, wenn es keine Buchungstabelle hat."""
    verbunden = {}
    for b in werte.merged_cells.ranges:
        for z in range(b.min_row, b.max_row + 1):
            for s in range(b.min_col, b.max_col + 1):
                verbunden[z, s] = (b.min_row, b.min_col)
    spalte, erg = None, []
    for z in range(1, werte.max_row + 1):
        namen = {}
        for s in range(1, werte.max_column + 1):
            namen.setdefault(kopfname(werte.cell(z, s).value), s)
        if all(n in namen for n in SPALTEN):
            spalte = namen
            continue
        if spalte is None or werte.row_dimensions[z].hidden:
            continue

        def zelle(name):
            pos = (z, spalte[name])
            if name in ("datum", "baustelle"):
                pos = verbunden.get(pos, pos)
            v, f = werte.cell(*pos).value, formeln.cell(*pos)
            wo = "Blatt „%s“, Zelle %s" % (werte.title, f.coordinate)
            if f.data_type == "f" and v is None:
                raise Abbruch(wo + ": Formel ohne gespeichertes Ergebnis. Bitte die Mappe in Excel öffnen und speichern.")
            if isinstance(v, str) and re.match(r"#(REF|BEZUG|NV|N/A|WERT|VALUE|DIV/0|NAME|NULL|ZAHL|NUM)", v.strip()):
                raise Abbruch("%s: Fehlerwert %s" % (wo, v))
            return v, wo

        def roh(name):
            pos = (z, spalte[name])
            return werte.cell(*(verbunden.get(pos, pos) if name in ("datum", "baustelle") else pos)).value

        if any(isinstance(roh(n), str) and SUMME.match(roh(n).strip()) for n in ("datum", "baustelle")):
            continue
        if all(leer(formeln.cell(z, spalte[n]).value) for n in SPALTEN if n not in ("datum", "baustelle")):
            if verbunden.get((z, spalte["datum"])) or verbunden.get((z, spalte["baustelle"])) or \
                    (leer(roh("datum")) and leer(roh("baustelle"))):
                continue
        w = {n: zelle(n) for n in SPALTEN}
        wo = "Blatt „%s“, Zeile %d" % (werte.title, z)
        if leer(w["baustelle"][0]):
            raise Abbruch(wo + ": Baustelle fehlt")
        tag = datum(*w["datum"])
        name = w["baustelle"][0]
        name = " ".join(str(int(name) if isinstance(name, float) and name.is_integer() else name).split())
        art = str(w["art"][0] or "").strip().casefold()
        if art not in ("stunden", "material"):
            raise Abbruch("%s: Art „%s“ ist weder Stunden noch Material" % (wo, w["art"][0]))
        menge = None if leer(w["menge"][0]) else zahl(*w["menge"])
        preis = None if leer(w["einzelpreis"][0]) else zahl(*w["einzelpreis"])
        if art == "stunden" and menge is None:
            raise Abbruch(wo + ": Menge fehlt")
        if not leer(w["gesamt"][0]):
            betrag = zahl(*w["gesamt"])
        elif menge is None or preis is None:
            raise Abbruch(wo + ": weder Gesamt noch Menge und Einzelpreis vorhanden")
        else:
            betrag = menge * preis
        erg.append((tag, name, art, menge, betrag.quantize(Decimal("0.01"), ROUND_HALF_UP)))
    return None if spalte is None else erg


def de(d):
    d = d.quantize(Decimal("0.01"), ROUND_HALF_UP) + Decimal(0)
    return "{:,.2f}".format(d if d else Decimal("0.00")).translate(str.maketrans(",.", ".,"))


def main(argv):
    if len(argv) != 1:
        raise Abbruch("Aufruf: python3 baustellen.py <arbeitsmappe.xlsx>")
    try:
        werte, formeln = openpyxl.load_workbook(argv[0], data_only=True), openpyxl.load_workbook(argv[0])
    except FileNotFoundError:
        raise Abbruch("Datei nicht gefunden: " + argv[0])
    except Exception:  # noqa: BLE001 – openpyxl wirft je nach Schaden sehr verschiedene Fehler
        raise Abbruch("Keine gültige Excel-Mappe: " + argv[0])
    blaetter = [lies_blatt(b, formeln[b.title]) for b in werte.worksheets if b.sheet_state == "visible"]
    if all(b is None for b in blaetter):
        raise Abbruch("Kein sichtbares Blatt mit einer Buchungstabelle gefunden")
    gruppen, anzeige = {}, {}
    for tag, name, art, menge, betrag in (x for b in blaetter if b for x in b):
        schluessel = name.casefold()
        if schluessel not in anzeige or (anzeige[schluessel] in (anzeige[schluessel].lower(), anzeige[schluessel].upper())
                                         and name not in (name.lower(), name.upper())):
            anzeige[schluessel] = name
        g = gruppen.setdefault((tag.strftime("%Y-%m"), schluessel), [Decimal(0)] * 3)
        if art == "stunden":
            g[0] += menge
            g[1] += betrag
        else:
            g[2] += betrag
    for (monat, schluessel), (std, lohn, mat) in sorted(gruppen.items()):
        print("%s | %s | Stunden: %s | Lohn: %s € | Material: %s € | Gesamt: %s €" % (
            monat, anzeige[schluessel], de(std), de(lohn), de(mat), de(lohn + mat)))
    print("Gesamtsumme: %s €" % de(sum((g[1] + g[2] for g in gruppen.values()), Decimal(0))))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main(sys.argv[1:])
    except Abbruch as e:
        sys.exit("Abbruch: %s" % e)
