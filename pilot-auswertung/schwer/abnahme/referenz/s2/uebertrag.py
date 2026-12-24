#!/usr/bin/env python3
"""Referenzlösung s2, geschrieben nur nach dem Auftragstext (vor dem Lesen der Abnahme)."""
import csv
import datetime as dt
import io
import os
import re
import sys
import tempfile
from decimal import ROUND_HALF_UP, Decimal

UMLAUT = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "AE", "Ö": "OE", "Ü": "UE"})


class Abbruch(Exception):
    pass


class Fehlerhaft(Exception):
    pass


def lies(pfad, spalten):
    try:
        roh = open(pfad, "rb").read()
    except OSError as e:
        raise Abbruch("Datei nicht lesbar: %s (%s)" % (pfad, e.strerror))
    try:
        text = roh.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = roh.decode("cp1252", errors="replace")
    zeilen = [[f.strip() for f in z] for z in csv.reader(io.StringIO(text, newline=""), delimiter=";")]
    zeilen = [z for z in zeilen if any(z)]
    if not zeilen:
        raise Abbruch("Datei ist leer: " + pfad)
    kopf = zeilen[0]
    fehlt = [s for s in spalten if s not in kopf]
    if fehlt:
        raise Abbruch("In %s fehlen Spalten: %s" % (pfad, ", ".join(fehlt)))
    idx = [kopf.index(s) for s in spalten]
    return [{s: (z[i] if i < len(z) else "") for s, i in zip(spalten, idx)} for z in zeilen[1:]]


def zahl(s, was):
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "")
    if not re.fullmatch(r"-?\d+(,\d+)?", s):
        raise Fehlerhaft("%s ist keine Zahl: „%s“" % (was, s))
    return Decimal(s.replace(",", "."))


def runde(d):
    return int(d.quantize(Decimal(1), ROUND_HALF_UP))


def feld(text, n):
    return re.sub(r"\s", " ", text).translate(UMLAUT)[:n].ljust(n)


def ziffern(wert, n, was):
    s = str(wert).zfill(n)
    if len(s) > n:
        raise Fehlerhaft(was + " passt nicht in das Feld")
    return s


def kennung(s, n, was):
    if not s:
        raise Fehlerhaft(was + " fehlt")
    if len(s.translate(UMLAUT)) > n:
        raise Fehlerhaft("%s ist zu lang: %s" % (was, s))
    return feld(s, n)


def auftrag_saetze(nr, koepfe, positionen, zuordnung):
    if not koepfe:
        raise Fehlerhaft("Positionen ohne Auftrag")
    if len(koepfe) > 1:
        raise Fehlerhaft("Kopfzeile mehrfach vorhanden")
    if not positionen:
        raise Fehlerhaft("keine Positionen")
    k = koepfe[0]
    nr_feld = kennung(nr, 10, "Auftragsnummer")
    try:
        if not re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", k["Datum"], re.A):
            raise ValueError
        datum = dt.datetime.strptime(k["Datum"], "%d.%m.%Y").strftime("%Y%m%d").zfill(8)
    except ValueError:
        raise Fehlerhaft("Datum ungültig: " + k["Datum"])
    if not re.fullmatch(r"\d{5}", k["PLZ"], re.A):
        raise Fehlerhaft("PLZ ungültig: " + k["PLZ"])
    fertig = []
    for p in positionen:
        if not re.fullmatch(r"\d+", p["Pos"], re.A):
            raise Fehlerhaft("Positionsnummer ungültig: " + p["Pos"])
        ziele = zuordnung.get(p["ArtikelA"])
        if not ziele:
            raise Fehlerhaft("Artikel ohne Zuordnung: " + p["ArtikelA"])
        werte = {(b, Decimal(1) if not f else zahl(f, "Faktor")) for b, f in ziele}
        if len(werte) > 1:
            raise Fehlerhaft("Zuordnung widersprüchlich: " + p["ArtikelA"])
        artikel_b, faktor = werte.pop()
        menge, preis = zahl(p["Menge"], "Menge"), zahl(p["Einzelpreis"], "Einzelpreis")
        rabatt_text = re.sub(r"\s*%$", "", p["Rabatt"])
        rabatt = zahl(rabatt_text, "Rabatt") if p["Rabatt"] else Decimal(0)
        if menge <= 0 or preis < 0 or not 0 <= rabatt <= 100 or faktor <= 0:
            raise Fehlerhaft("Zahl außerhalb des erlaubten Bereichs in Position " + p["Pos"])
        fertig.append((int(p["Pos"]), kennung(artikel_b, 10, "ArtikelB"), runde(menge * faktor * 100),
                       runde(menge * preis * (100 - rabatt))))
    fertig.sort(key=lambda x: x[0])
    summe = sum(x[3] for x in fertig)
    saetze = ["K" + nr_feld + datum + kennung(k["Kundennr"], 8, "Kundennummer") + feld(k["Name"], 25) + k["PLZ"]
              + feld(k["Ort"], 12) + ziffern(summe, 11, "Auftragssumme")]
    for i, (_, b, menge, betrag) in enumerate(fertig, 1):
        saetze.append(("P" + nr_feld + ziffern(i, 4, "Positionsnummer") + b + ziffern(menge, 10, "Menge")
                       + ziffern(betrag, 11, "Betrag")).ljust(80))
    assert all(len(s) == 80 for s in saetze)
    return saetze, summe


def schreibe(pfad, text):
    ordner = os.path.dirname(os.path.abspath(pfad))
    fd, tmp = tempfile.mkstemp(dir=ordner, prefix=".uebertrag-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, pfad)
    except OSError:
        os.unlink(tmp)
        raise


def main(argv):
    if len(argv) != 5:
        raise Abbruch("Aufruf: python3 uebertrag.py <auftraege.csv> <positionen.csv> <zuordnung.csv> <ausgabedatei.txt> <statusdatei>")
    auftraege = lies(argv[0], ["Auftragsnr", "Datum", "Kundennr", "Name", "PLZ", "Ort"])
    positionen = lies(argv[1], ["Auftragsnr", "Pos", "ArtikelA", "Menge", "Einzelpreis", "Rabatt"])
    zuordnung = {}
    for z in lies(argv[2], ["ArtikelA", "ArtikelB", "Faktor"]):
        zuordnung.setdefault(z["ArtikelA"], []).append((z["ArtikelB"], z["Faktor"]))
    erledigt = []
    if os.path.exists(argv[4]):
        try:
            erledigt = [z.strip() for z in open(argv[4], encoding="utf-8") if z.strip()]
        except (OSError, UnicodeDecodeError):
            raise Abbruch("Statusdatei nicht lesbar: " + argv[4])
    koepfe, zeilen = {}, {}
    for a in auftraege:
        koepfe.setdefault(a["Auftragsnr"], []).append(a)
    for p in positionen:
        zeilen.setdefault(p["Auftragsnr"], []).append(p)
    saetze, neu, summe, alt, falsch = [], [], 0, 0, 0
    for nr in dict.fromkeys(list(koepfe) + list(zeilen)):
        if nr in erledigt:
            alt += 1
            print("Hinweis: Auftrag %s wurde schon übertragen und bleibt unverändert." % nr, file=sys.stderr)
            continue
        try:
            s, betrag = auftrag_saetze(nr, koepfe.get(nr, []), zeilen.get(nr, []), zuordnung)
        except Fehlerhaft as e:
            falsch += 1
            print("Fehlerhaft: Auftrag %s nicht übertragen: %s" % (nr or "(ohne Nummer)", e), file=sys.stderr)
            continue
        saetze += s
        summe += betrag
        neu.append(nr)
    try:
        schreibe(argv[3], "".join(s + "\n" for s in saetze))
    except OSError as e:
        raise Abbruch("Ausgabedatei nicht schreibbar: %s (%s)" % (argv[3], e.strerror))
    try:
        schreibe(argv[4], "".join(n + "\n" for n in erledigt + neu))
    except OSError as e:
        schreibe(argv[3], "")
        raise Abbruch("Statusdatei nicht schreibbar, nichts übertragen: %s (%s)" % (argv[4], e.strerror))
    print("Neu uebertragen: %d\nUebersprungen: %d\nFehlerhaft: %d" % (len(neu), alt, falsch))
    print("Summe: %s €" % "{:,.2f}".format(Decimal(summe) / 100).translate(str.maketrans(",.", ".,")))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main(sys.argv[1:])
    except Abbruch as e:
        sys.exit("Abbruch: %s" % e)
