#!/usr/bin/env python3
"""Referenzlösung p3 (Heizkosten 30/70): nur zur Prüfung, dass die Abnahme lauffähig und fair ist."""
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def zahl(s):
    s = s.strip().replace(" ", "").replace(" ", "").replace("€", "")
    if re.fullmatch(r"-?(\d{1,3}(\.\d{3})*(,\d+)?|\d+(,\d+)?)", s):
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


def fehler(text):
    print(text, file=sys.stderr)
    return 1


def main(argv):
    if len(argv) != 3:
        return fehler("Aufruf: python3 heizkosten.py <datei.csv> <gesamtkosten>")
    try:
        gesamt = zahl(argv[2])
    except (ValueError, InvalidOperation):
        return fehler(f"Gesamtkosten „{argv[2]}“ sind kein Betrag (Beispiel: 1.234,56).")
    if gesamt < 0:
        return fehler("Gesamtkosten dürfen nicht negativ sein.")
    try:
        zeilen = [z for z in lies(argv[1]).splitlines() if z.strip()]
    except OSError:
        return fehler(f"Datei nicht gefunden oder nicht lesbar: {argv[1]}")
    mieter = []
    for nr, z in enumerate(zeilen[1:], start=2):
        teile = [t.strip() for t in z.split(";")]
        if len(teile) < 4 or not all(teile[:4]):
            return fehler(f"Zeile {nr}: unvollständig (erwartet Mieter;Flaeche;ZaehlerStart;ZaehlerEnd).")
        try:
            flaeche, start, ende = zahl(teile[1]), zahl(teile[2]), zahl(teile[3])
        except (ValueError, InvalidOperation):
            return fehler(f"Zeile {nr}: Fläche oder Zählerstand ist keine Zahl.")
        if flaeche < 0 or ende < start:
            return fehler(f"Zeile {nr}: negative Fläche oder Zählerende kleiner als Zählerstart.")
        mieter.append((teile[0], flaeche, ende - start))
    if not mieter:
        return fehler("Keine Mieter in der Datei.")
    sum_fl = sum(m[1] for m in mieter)
    sum_v = sum(m[2] for m in mieter)
    if sum_fl == 0:
        return fehler("Gesamtfläche ist 0.")
    if sum_v == 0 and gesamt > 0:
        return fehler("Gesamtverbrauch ist 0 – Verbrauchsanteil kann nicht verteilt werden.")
    fix, verbrauch = gesamt * Decimal("0.3"), gesamt * Decimal("0.7")
    print(f"Gesamtkosten: {de(gesamt)} €")
    for name, fl, v in mieter:
        anteil = fix * fl / sum_fl + (verbrauch * v / sum_v if sum_v else 0)
        print(f"Mieter {name}: {de(anteil)} €")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
