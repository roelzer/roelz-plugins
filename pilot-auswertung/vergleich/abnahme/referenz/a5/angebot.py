"""Angebotsrechner (Referenzlösung 1.4.0, nur zum Prüfen der Abnahme, kein Arm)."""
import csv
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

VERSION = "1.4.0"
MWST = Decimal("0.19")
CENT = Decimal("0.01")


class Eingabefehler(Exception):
    pass


def lies_zahl(text, was):
    s = text.strip()
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "")
    elif "." in s:
        raise Eingabefehler(f"{was} {text!r}: bitte Komma als Dezimalzeichen")
    try:
        return Decimal(s.replace(",", "."))
    except InvalidOperation:
        raise Eingabefehler(f"{was} {text!r} ist keine Zahl")


def runde(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)


def euro(betrag):
    s = f"{betrag:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def menge_text(menge):
    return format(menge.normalize(), "f").replace(".", ",")


def lies_positionen(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        zeilen = list(csv.DictReader(f, delimiter=";"))
    positionen = []
    for nr, z in enumerate(zeilen, start=2):
        try:
            menge = lies_zahl(z["Menge"], "Menge")
            preis = lies_zahl(z["Einzelpreis"], "Einzelpreis")
        except Eingabefehler as e:
            raise Eingabefehler(f"Zeile {nr}: {e}")
        positionen.append({"nr": z["Pos"], "text": z["Beschreibung"], "menge": menge,
                           "einheit": z["Einheit"], "preis": preis, "betrag": runde(menge * preis)})
    return positionen


def rechne(positionen, rabatt=None):
    zwischen = sum((p["betrag"] for p in positionen), Decimal("0"))
    abzug = runde(zwischen * rabatt / 100) if rabatt else Decimal("0")
    netto = zwischen - abzug
    mwst = runde(netto * MWST)
    return zwischen, abzug, netto, mwst, netto + mwst


def druck(positionen, rabatt=None):
    zeilen = [f"{'Pos':<4} {'Beschreibung':<30} {'Menge':>7} {'Einheit':<8} {'Einzelpreis':>12} {'Betrag':>12}"]
    for p in positionen:
        zeilen.append(f"{p['nr']:<4} {p['text']:<30} {menge_text(p['menge']):>7} {p['einheit']:<8} "
                      f"{euro(p['preis']):>12} {euro(p['betrag']):>12}")
    zwischen, abzug, netto, mwst, brutto = rechne(positionen, rabatt)
    zeilen.append("")
    if rabatt:
        zeilen += [f"{'Zwischensumme:':<14}{euro(zwischen):>14}",
                   f"{'Rabatt ' + menge_text(rabatt) + ' %:':<14}{'-' + euro(abzug):>14}"]
    zeilen += [f"{'Netto:':<14}{euro(netto):>14}", f"{'MwSt 19 %:':<14}{euro(mwst):>14}", f"{'Brutto:':<14}{euro(brutto):>14}"]
    return "\n".join(zeilen)


def main(argv):
    rabatt = None
    if "--rabatt" in argv:
        i = argv.index("--rabatt")
        try:
            rabatt = lies_zahl(argv[i + 1], "Rabatt") if i + 1 < len(argv) else None
        except Eingabefehler as e:
            print(f"Fehler: {e}", file=sys.stderr)
            return 2
        if rabatt is None or not (0 < rabatt <= 100):
            print("Fehler: Rabatt muss über 0 und höchstens 100 Prozent sein", file=sys.stderr)
            return 2
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 1:
        print("Aufruf: python3 angebot.py <positionen.csv> [--rabatt <Prozent>]", file=sys.stderr)
        return 2
    try:
        print(druck(lies_positionen(argv[0]), rabatt))
    except OSError as e:
        print(f"Fehler: Datei nicht lesbar ({e.strerror})", file=sys.stderr)
        return 2
    except Eingabefehler as e:
        print(f"Fehler: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
