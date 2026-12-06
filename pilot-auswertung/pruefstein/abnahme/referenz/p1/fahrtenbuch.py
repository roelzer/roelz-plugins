#!/usr/bin/env python3
"""Referenzlösung p1 (Fahrtenbuch): nur zur Prüfung, dass die Abnahme lauffähig und fair ist."""
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

SATZ = Decimal("0.30")


def zahl(s):
    s = s.strip().replace(" ", "").replace(" ", "")
    if re.fullmatch(r"\d{1,3}(\.\d{3})*(,\d+)?|\d+(,\d+)?", s):
        return Decimal(s.replace(".", "").replace(",", "."))
    raise ValueError(s)


def de(d):
    d = d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{d:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def lies(pfad):
    roh = open(pfad, "rb").read()
    try:
        return roh.decode("utf-8-sig")
    except UnicodeDecodeError:
        return roh.decode("cp1252")


def main(argv):
    if len(argv) != 2:
        print("Aufruf: python3 fahrtenbuch.py <fahrten.csv>", file=sys.stderr)
        return 2
    try:
        zeilen = lies(argv[1]).splitlines()
    except OSError:
        print(f"Datei nicht gefunden oder nicht lesbar: {argv[1]}", file=sys.stderr)
        return 1
    zeilen = [z for z in zeilen if z.strip()]
    if not zeilen:
        print("Die Datei ist leer (keine Kopfzeile).", file=sys.stderr)
        return 1
    summe = Decimal(0)
    for nr, z in enumerate(zeilen[1:], start=2):
        teile = [t.strip() for t in z.split(";")]
        if len(teile) < 4:
            print(f"Zeile {nr}: zu wenige Spalten.", file=sys.stderr)
            return 1
        try:
            km = zahl(teile[3])
        except (ValueError, InvalidOperation):
            print(f"Zeile {nr}: Kilometer „{teile[3]}“ ist keine Zahl.", file=sys.stderr)
            return 1
        summe += km
    print(f"Gesamtstrecke: {de(summe)} km")
    print(f"Erstattung: {de(summe * SATZ)} €")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
