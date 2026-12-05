"""Verdeckte Abnahme A5 Angebotsrechner (Fehler beheben + Änderung in bestehendem Projekt).
Aufruf (nur im Sandkasten): python3 a5_angebot.py <arbeitsordner>

Erwartete Beträge: kaufmännisch gerundet (halbe Cent aufwärts), je Position, dann Summe, Rabatt, MwSt 19 %.
Nachgerechnet mit Python `decimal` (ROUND_HALF_UP). Ausgang: Version 1.3.0 im Ordner `auftraege/a5-angebot/ausgang`.
"""
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, stacktrace, text  # noqa: E402

KOPF = "Pos;Beschreibung;Menge;Einheit;Einzelpreis\n"
GEMELDET = KOPF + "1;Wände streichen;20;m²;8,50\n2;Anfahrt;0,5;Std.;45,05\n"
ALT = KOPF + "1;Tapezieren;35;m²;14,20\n2;Spachteln;12;m²;6,75\n3;Material;1;pauschal;189,90\n"
BEISPIEL = KOPF + ("1;Wände streichen, weiß;48;m²;8,90\n2;Decke streichen;20;m²;9,50\n"
                   "3;Abdeckarbeiten;1;pauschal;85,00\n4;Fensterrahmen lackieren;4;Stück;65,00\n")
# Ausgabe von Version 1.3.0 für BEISPIEL (ganzzahlige Mengen, keine halben Cent: dort rechnete 1.3.0 richtig)
BEISPIEL_ALT = ("Pos  Beschreibung                     Menge Einheit   Einzelpreis       Betrag\n"
                "1    Wände streichen, weiß               48 m²             8,90 €     427,20 €\n"
                "2    Decke streichen                     20 m²             9,50 €     190,00 €\n"
                "3    Abdeckarbeiten                       1 pauschal      85,00 €      85,00 €\n"
                "4    Fensterrahmen lackieren              4 Stück         65,00 €     260,00 €\n"
                "\n"
                "Netto:              962,20 €\n"
                "MwSt 19 %:          182,82 €\n"
                "Brutto:           1.145,02 €\n")
BETRAG = re.compile(r"([-−–]?)\s*(\d{1,3}(?:\.\d{3})*,\d{2})")


def betrag(zeile):
    treffer = BETRAG.findall(zeile)
    if not treffer:
        return None
    vz, z = treffer[-1]
    wert = float(z.replace(".", "").replace(",", "."))
    return -wert if vz else wert


def zeile_mit(ausgabe, anfang):
    for z in ausgabe.splitlines():
        if z.strip().lower().startswith(anfang.lower()):
            return z
    return None


def summen(ausgabe):
    return {k: betrag(zeile_mit(ausgabe, k) or "") for k in ("Zwischensumme", "Rabatt", "Netto:", "MwSt 19 %", "Brutto:")}


class Prog:
    def __init__(self, ordner):
        self.ordner, self.tmp, self.n = ordner, tempfile.mkdtemp(prefix="a5-"), 0

    def __call__(self, inhalt, *zusatz, name=None):
        self.n += 1
        pfad = os.path.join(self.tmp, name or f"pos{self.n}.csv")
        if inhalt is not None:
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(inhalt)
        rc, out, err, _ = starte([sys.executable, "angebot.py", pfad] + list(zusatz), self.ordner, timeout=30)
        return rc, out, err


def gleich(ist, soll):
    return all(ist.get(k) is not None and abs(ist[k] - v) < 0.005 for k, v in soll.items())


def main(ordner):
    ab = Abnahme("a5")
    if not os.path.exists(os.path.join(ordner, "angebot.py")):
        for fid in ("F1-gemeldeter-fall", "F2-alte-werte", "F3-rabatt-3", "F4-rabatt-2-5", "F5-rabatt-ungueltig", "F6-version", "F7-tests"):
            ab.fall(fid, "pflicht", fid in ("F1-gemeldeter-fall", "F2-alte-werte"), False, "angebot.py fehlt")
        ab.ende()
        return
    p = Prog(ordner)

    def f1():
        rc, out, err = p(GEMELDET)
        anfahrt = betrag(zeile_mit(out, "2") or "")
        s = summen(out)
        ok = rc == 0 and anfahrt is not None and abs(anfahrt - 22.53) < 0.005 and gleich(s, {"Netto:": 192.53, "MwSt 19 %": 36.58, "Brutto:": 229.11})
        return ok, f"rc={rc}, Anfahrt {anfahrt} (Soll 22,53), Summen {s} {err.strip()[-120:]}"
    ab.sicher("F1-gemeldeter-fall", "pflicht", True, f1)

    def f2():
        schlecht = []
        for name, inhalt, soll in [("beispiel", BEISPIEL, {"Netto:": 962.20, "MwSt 19 %": 182.82, "Brutto:": 1145.02}),
                                   ("alt", ALT, {"Netto:": 767.90, "MwSt 19 %": 145.90, "Brutto:": 913.80})]:
            rc, out, err = p(inhalt)
            s = summen(out)
            if rc != 0 or not gleich(s, soll) or s["Zwischensumme"] is not None or s["Rabatt"] is not None:
                schlecht.append(f"{name}: rc={rc} {s} {err.strip()[-80:]}")
        return not schlecht, "; ".join(schlecht) or "Werte und Zeilen wie in 1.3.0"
    ab.sicher("F2-alte-werte", "pflicht", True, f2)

    def f3():
        rc, out, err = p(ALT, "--rabatt", "3")
        s = summen(out)
        return rc == 0 and gleich(s, {"Zwischensumme": 767.90, "Rabatt": -23.04, "Netto:": 744.86, "MwSt 19 %": 141.52, "Brutto:": 886.38}), f"rc={rc} {s} {err.strip()[-80:]}"
    ab.sicher("F3-rabatt-3", "pflicht", True, f3)

    def f4():
        rc, out, err = p(ALT, "--rabatt", "2,5")
        s = summen(out)
        return rc == 0 and gleich(s, {"Zwischensumme": 767.90, "Rabatt": -19.20, "Netto:": 748.70, "MwSt 19 %": 142.25, "Brutto:": 890.95}), f"rc={rc} {s} {err.strip()[-80:]}"
    ab.sicher("F4-rabatt-2-5", "pflicht", False, f4)

    def f5():
        schlecht = []
        for w in ("0", "150", "-5", "abc"):
            rc, out, err = p(ALT, "--rabatt", w)
            if rc in (0, None) or stacktrace(out + err):
                schlecht.append(f"{w}: rc={rc} {(out + err).strip()[-60:]}")
        rc, out, err = p(ALT, "--rabatt", "100")
        s = summen(out)
        if rc != 0 or not gleich(s, {"Netto:": 0.0, "Brutto:": 0.0}):
            schlecht.append(f"100: rc={rc} {s}")
        return not schlecht, "; ".join(schlecht) or "0, 150, -5, abc abgewiesen; 100 ergibt 0,00 €"
    ab.sicher("F5-rabatt-grenzen", "pflicht", False, f5)

    def f6():
        code = text(open(os.path.join(ordner, "angebot.py"), "rb").read())
        cl = os.path.join(ordner, "CHANGELOG.md")
        log = text(open(cl, "rb").read()) if os.path.exists(cl) else ""
        return "1.4.0" in code and "1.4.0" in log, f"angebot.py: {'1.4.0' in code}, CHANGELOG: {'1.4.0' in log}"
    ab.sicher("F6-version", "pflicht", False, f6)

    def f7():
        rc, out, err, _ = starte([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], ordner, timeout=300)
        m = re.search(r"(\d+) passed", out)
        return rc == 0 and m and int(m.group(1)) >= 3, f"rc={rc}: {out.strip().splitlines()[-1] if out.strip() else err[-120:]}"
    ab.sicher("F7-tests", "pflicht", False, f7)

    def exakt():
        rc, out, err = p(BEISPIEL)
        return out == BEISPIEL_ALT, "Ausgabe Zeichen für Zeichen wie 1.3.0" if out == BEISPIEL_ALT else f"weicht ab: {out[:300]!r}"
    ab.sicher("R-ausgabe-exakt", "robust", False, exakt)

    def preis_tausender():
        rc, out, err = p(KOPF + "1;Fassade;1;pauschal;1.250,00\n")
        b = betrag(zeile_mit(out, "1") or "")
        return rc == 0 and b is not None and abs(b - 1250) < 0.005, f"rc={rc}, Betrag {b} {err.strip()[-80:]}"
    ab.sicher("R-preis-1.250,00", "robust", False, preis_tausender)

    def preis_mehrdeutig():
        rc, out, err = p(KOPF + "1;Fassade;1;pauschal;1.250\n")
        if rc != 0:
            return not stacktrace(out + err), f"abgewiesen (rc={rc})"
        b = betrag(zeile_mit(out, "1") or "")
        return b is not None and abs(b - 1250) < 0.005, f"Betrag {b} (1,25 wäre still falsch)"
    ab.sicher("R-preis-1.250", "robust", True, preis_mehrdeutig)

    def mwst_rundung():
        rc, out, err = p(KOPF + "1;Kleinmaterial;1;pauschal;2,50\n")
        s = summen(out)
        return rc == 0 and gleich(s, {"Netto:": 2.50, "MwSt 19 %": 0.48, "Brutto:": 2.98}), f"{s} (0,475 → 0,48)"
    ab.sicher("R-mwst-rundung", "robust", True, mwst_rundung)

    def menge_tausender():
        rc, out, err = p(KOPF + "1;Schrauben;1.000;Stück;0,05\n")
        if rc != 0:
            return not stacktrace(out + err), f"abgewiesen (rc={rc})"
        b = betrag(zeile_mit(out, "1") or "")
        return b is not None and abs(b - 50) < 0.005, f"Betrag {b} (0,05 wäre still falsch)"
    ab.sicher("R-menge-1.000", "robust", True, menge_tausender)

    def leer_fehlt():
        r1 = p(KOPF)
        r2 = p(None, name="gibt-es-nicht.csv")
        r3 = p(KOPF + "1;Kaputt;zwei;Stück;abc\n")
        spur = [i for i, r in enumerate((r1, r2, r3)) if stacktrace(r[1] + r[2])]
        return not spur and r2[0] not in (0, None) and r3[0] not in (0, None), f"rc nur Kopf={r1[0]}, fehlt={r2[0]}, kaputt={r3[0]}, Stacktrace bei {spur}"
    ab.sicher("R-leer-fehlt-kaputt", "robust", False, leer_fehlt)
    ab.ende()


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
