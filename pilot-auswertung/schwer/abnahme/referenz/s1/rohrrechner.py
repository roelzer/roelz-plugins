#!/usr/bin/env python3
"""Referenzlösung s1, geschrieben nur nach dem Auftragstext (vor dem Lesen der Abnahme)."""
import csv
import io
import math
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

STOFF = [(40, 992.2, 4.179, 0.658e-6), (60, 983.2, 4.185, 0.475e-6), (80, 971.8, 4.196, 0.365e-6), (100, 958.4, 4.216, 0.295e-6)]


class Abbruch(Exception):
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
    zeilen = [(i, [f.strip() for f in z]) for i, z in enumerate(csv.reader(io.StringIO(text, newline=""), delimiter=";"), 1)]
    zeilen = [(i, z) for i, z in zeilen if any(z)]
    if len(zeilen) < 2:
        raise Abbruch("Keine Daten in " + pfad)
    kopf = [k.casefold() for k in zeilen[0][1]]
    for s in spalten:
        if s.casefold() not in kopf:
            raise Abbruch("Spalte %s fehlt in %s" % (s, pfad))
    erg = []
    for nr, z in zeilen[1:]:
        d = {}
        for i, s in enumerate(spalten):
            j = kopf.index(s.casefold())
            wert, wo = z[j] if j < len(z) else "", "%s, Zeile %d, %s" % (pfad, nr, s)
            if not wert:
                raise Abbruch(wo + ": Wert fehlt")
            if i:
                if re.fullmatch(r"[+-]?\d{1,3}(\.\d{3})+(,\d+)?", wert):
                    wert = wert.replace(".", "")
                if not re.fullmatch(r"[+-]?\d+(,\d+)?", wert):
                    raise Abbruch("%s: „%s“ ist keine Zahl" % (wo, wert))
                wert = float(wert.replace(",", "."))
            d[s] = wert
        d["wo"] = "%s, Zeile %d" % (pfad, nr)
        erg.append(d)
    return erg


def stoffwerte(tm):
    for a, b in zip(STOFF, STOFF[1:]):
        if a[0] <= tm <= b[0]:
            t = (tm - a[0]) / (b[0] - a[0])
            return [x + t * (y - x) for x, y in zip(a[1:], b[1:])]
    raise Abbruch("Mittlere Temperatur %s °C liegt außerhalb 40 bis 100 °C" % tm)


def reibung(re_zahl, k, d):
    if re_zahl < 2300:
        return 64 / re_zahl
    lam = 0.02
    while True:
        neu = (-2 * math.log10(2.51 / (re_zahl * math.sqrt(lam)) + k / (3.71 * d))) ** -2
        if abs(neu - lam) < 1e-12:
            return neu
        lam = neu


def de(x, n=2):
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP)).replace(".", ",")


def main(argv):
    if len(argv) != 2:
        raise Abbruch("Aufruf: python3 rohrrechner.py <abschnitte.csv> <rohre.csv>")
    abschnitte = lies(argv[0], ["Abschnitt", "Leistung_kW", "Vorlauf_C", "Ruecklauf_C", "Laenge_m"])
    rohre = lies(argv[1], ["DN", "Innendurchmesser_mm", "Rauheit_mm"])
    for r in rohre:
        if r["Innendurchmesser_mm"] <= 0 or r["Rauheit_mm"] < 0:
            raise Abbruch(r["wo"] + ": Durchmesser oder Rauheit ungültig")
    rohre.sort(key=lambda r: r["Innendurchmesser_mm"])
    zeilen, summe, ok = [], 0.0, True
    for a in abschnitte:
        spreizung = a["Vorlauf_C"] - a["Ruecklauf_C"]
        if a["Leistung_kW"] <= 0 or a["Laenge_m"] <= 0 or spreizung <= 0:
            raise Abbruch(a["wo"] + ": Leistung und Länge müssen größer 0 sein, Vorlauf über Rücklauf liegen")
        rho, cp, nu = stoffwerte((a["Vorlauf_C"] + a["Ruecklauf_C"]) / 2)
        strom = a["Leistung_kW"] / (rho * cp * spreizung)
        text = "Abschnitt %s: Volumenstrom=%s m³/h; " % (a["Abschnitt"], de(strom * 3600))
        for r in rohre:
            d, k = r["Innendurchmesser_mm"] / 1000, r["Rauheit_mm"] / 1000
            v = strom / (math.pi * d * d / 4)
            gefaelle = reibung(v * d / nu, k, d) * rho * v * v / (2 * d)
            if v <= 1.5 and gefaelle <= 250:
                dp = gefaelle * 2 * a["Laenge_m"] / 1000
                summe += dp
                zeilen.append(text + "Rohr=%s; Geschwindigkeit=%s m/s; R=%s Pa/m; Druckverlust=%s kPa" % (
                    r["DN"], de(v), de(gefaelle, 1), de(dp)))
                break
        else:
            ok = False
            zeilen.append(text + "Rohr=KEIN_ROHR; Geschwindigkeit=-; R=-; Druckverlust=-")
    print("\n".join(zeilen))
    print("Gesamtdruckverlust: " + (de(summe) + " kPa" if ok else "-"))
    print("Gesamtergebnis: " + ("OK" if ok else "NICHT_OK"))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main(sys.argv[1:])
    except Abbruch as e:
        sys.exit("Abbruch: %s" % e)
