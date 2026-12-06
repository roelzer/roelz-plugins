"""Angebotsrechner: liest Positionen aus einer CSV-Datei und druckt das Angebot mit Mehrwertsteuer."""
import csv
import sys

VERSION = "1.3.0"
MWST = 0.19


def lies_menge(text):
    return int(float(text.replace(",", ".")))


def lies_preis(text):
    return float(text.replace(",", "."))


def euro(betrag):
    s = f"{betrag:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def menge_text(menge):
    return str(menge).replace(".", ",")


def lies_positionen(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        zeilen = list(csv.DictReader(f, delimiter=";"))
    positionen = []
    for z in zeilen:
        menge = lies_menge(z["Menge"])
        preis = lies_preis(z["Einzelpreis"])
        positionen.append({
            "nr": z["Pos"], "text": z["Beschreibung"], "menge": menge,
            "einheit": z["Einheit"], "preis": preis, "betrag": round(menge * preis, 2),
        })
    return positionen


def rechne(positionen):
    netto = round(sum(p["betrag"] for p in positionen), 2)
    mwst = round(netto * MWST, 2)
    return netto, mwst, round(netto + mwst, 2)


def druck(positionen):
    zeilen = [f"{'Pos':<4} {'Beschreibung':<30} {'Menge':>7} {'Einheit':<8} {'Einzelpreis':>12} {'Betrag':>12}"]
    for p in positionen:
        zeilen.append(f"{p['nr']:<4} {p['text']:<30} {menge_text(p['menge']):>7} {p['einheit']:<8} "
                      f"{euro(p['preis']):>12} {euro(p['betrag']):>12}")
    netto, mwst, brutto = rechne(positionen)
    zeilen += ["",
               f"{'Netto:':<14}{euro(netto):>14}",
               f"{'MwSt 19 %:':<14}{euro(mwst):>14}",
               f"{'Brutto:':<14}{euro(brutto):>14}"]
    return "\n".join(zeilen)


def main(argv):
    if len(argv) != 1:
        print("Aufruf: python3 angebot.py <positionen.csv>", file=sys.stderr)
        return 2
    print(druck(lies_positionen(argv[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
