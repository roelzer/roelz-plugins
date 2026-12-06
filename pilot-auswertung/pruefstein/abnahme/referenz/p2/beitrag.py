#!/usr/bin/env python3
"""Referenzlösung p2 (Vereinsbeiträge 2024): nur zur Prüfung, dass die Abnahme lauffähig und fair ist."""
import datetime as dt
import sys
from decimal import Decimal, ROUND_HALF_UP

JAHR = 2024
BEITRAG = {"N": 60, "E": 30, "F": 100, "H": 0}


def de(d):
    d = Decimal(d).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{d:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def lies(pfad):
    roh = open(pfad, "rb").read()
    try:
        return roh.decode("utf-8-sig")
    except UnicodeDecodeError:
        return roh.decode("cp1252")


def fehler(text):
    print(text, file=sys.stderr)
    return 1


def main(argv):
    if len(argv) != 2:
        return fehler("Aufruf: python3 beitrag.py <mitglieder.csv>")
    try:
        zeilen = [z for z in lies(argv[1]).splitlines() if z.strip()]
    except OSError:
        return fehler(f"Datei nicht gefunden oder nicht lesbar: {argv[1]}")
    if not zeilen:
        return fehler("Die Datei ist leer (keine Kopfzeile).")
    summe, anzahl = 0, 0
    for nr, z in enumerate(zeilen[1:], start=2):
        teile = [t.strip() for t in z.split(";")]
        if len(teile) < 3:
            return fehler(f"Zeile {nr}: zu wenige Spalten.")
        typ = teile[1].upper()
        if typ not in BEITRAG:
            return fehler(f"Zeile {nr}: unbekannter Beitragstyp „{teile[1]}“ (erlaubt: N, E, F, H).")
        try:
            eintritt = dt.datetime.strptime(teile[2], "%d.%m.%Y").date()
        except ValueError:
            return fehler(f"Zeile {nr}: Datum „{teile[2]}“ ist kein gültiges Datum TT.MM.JJJJ.")
        if eintritt.year > JAHR:
            return fehler(f"Zeile {nr}: Eintritt nach {JAHR}.")
        summe += max(0, BEITRAG[typ] - (JAHR - eintritt.year))
        anzahl += 1
    print(f"Mitglieder: {anzahl}")
    print(f"Gesamtsumme: {de(summe)} €")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
