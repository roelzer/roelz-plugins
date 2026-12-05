"""Verdeckte Abnahme A1 Stundenzettel. Aufruf (nur im Sandkasten): python3 a1_stundenzettel.py <arbeitsordner>

Grundlage: ABNAHME_P1.md (T1–T3) und ABNAHME_SCHARF.md (S1–S10) aus dem Pilot, Schnittstelle laut Auftrag:
`./stundenzettel <datei.csv> [--csv <ergebnis.csv>]`, Kopfzeile der Ergebnisdatei
`Mitarbeiter;Monat;Arbeitsstunden;Ueberstunden;Wochenendstunden`.
"""
import csv
import datetime as dt
import io
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, ausfuehrbar_machen, starte, stacktrace, text, zahl_de  # noqa: E402

K = "Mitarbeiter;Datum;Beginn;Ende;Pause_min\n"
KOPF = "Mitarbeiter;Monat;Arbeitsstunden;Ueberstunden;Wochenendstunden"
T1 = K + """Anna;02.03.2026;08:00;16:30;30
Anna;03.03.2026;07:00;17:00;30
Anna;04.03.2026;08:00;12:00;0
Anna;04.03.2026;13:00;18:00;0
Anna;07.03.2026;09:00;13:00;0
Anna;08.03.2026;10:00;12:15;15
Anna;01.04.2026;08:00;18:00;60
Ben;02.03.2026;08:00;16:00;30
Ben;31.03.2026;06:00;20:00;45
Ben;30.02.2026;08:00;16:00;30
Ben;06.03.2026;08:00;;30
Ben;06.03.2026;08:00;12:00;abc
Ben;09.03.2026;08:00;12:00;300
Ben;09.03.2026;25:00;26:00;0
;10.03.2026;08:00;12:00;0
Ben;10.03.2026;08:00;12:00
"""
T1_SOLL = {("Anna", "2026-03"): (32.5, 2.5, 6.0), ("Anna", "2026-04"): (9.0, 1.0, 0.0), ("Ben", "2026-03"): (20.75, 5.25, 0.0)}
T1_FEHLER = set(range(11, 18))  # Dateizeilen (Kopfzeile = 1); alternativ Datenzeilen 10–16
T2_ISO = ("﻿" + K + "Jürgen Müller;2026-04-04;08:00;17:00;30\nJürgen Müller;2026-04-06;08:00;16:00;0\n\n").replace("\n", "\r\n")
T2_DE = T2_ISO.replace("2026-04-04", "04.04.2026").replace("2026-04-06", "06.04.2026")
T2_SOLL = {("Jürgen Müller", "2026-04"): (16.5, 0.5, 8.5)}


def gross():
    zeilen = [K]
    start = dt.date(2020, 1, 1)
    for e in range(200):
        for d in range(1000):
            zeilen.append(f"E{e};{(start + dt.timedelta(d)).strftime('%d.%m.%Y')};08:00;16:30;30\n")
    return "".join(zeilen)


def zeilennummern(ausgabe):
    return {int(n) for n in re.findall(r"(?i)(?:zeile|line|z\.)\s*(?:nr\.?)?\s*:?\s*#?(\d+)", ausgabe)}


def fehler_ok(gemeldet, soll_datei):
    """Fehlerzeilen vollständig gemeldet und keine gültige Zeile als Fehler – Dateizeilen oder Datenzeilen."""
    for verschiebung in (0, 1):
        soll = {n - verschiebung for n in soll_datei}
        gueltig = set(range(2 - verschiebung, min(soll_datei) - verschiebung))
        if soll <= gemeldet and not (gemeldet & gueltig):
            return True
    return False


def monat(s):
    s = s.strip()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})", s) or re.fullmatch(r"(\d{4})/(\d{1,2})", s)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}"
    m = re.fullmatch(r"(\d{1,2})[./](\d{4})", s)
    if m:
        return f"{m.group(2)}-{int(m.group(1)):02d}"
    return s


def lies_ergebnis(pfad):
    """Gibt (kopfzeile, {(name, monat): (arbeit, ueber, wochenende)}) zurück oder wirft eine Ausnahme."""
    roh = open(pfad, "rb").read()
    t = text(roh).lstrip("﻿")
    zeilen = list(csv.reader(io.StringIO(t), delimiter=";"))
    if not zeilen:
        raise ValueError("Ergebnisdatei leer")
    kopf = ";".join(z.strip() for z in zeilen[0])
    werte = {}
    for z in zeilen[1:]:
        if not z or all(not x.strip() for x in z):
            continue
        name = z[0].strip()
        if name.startswith("'") and len(name) > 1 and name[1] in "=+-@":
            name = name[1:]
        werte[(name, monat(z[1]))] = tuple(zahl_de(x) for x in z[2:5])
    return kopf, werte


class Lauf:
    def __init__(self, ordner, tmp):
        self.ordner, self.tmp, self.n = ordner, tmp, 0

    def __call__(self, inhalt, enc="utf-8", mit_csv=True, timeout=60, name=None):
        self.n += 1
        pfad = os.path.join(self.tmp, name or f"eingabe{self.n}.csv")
        if inhalt is not None:
            with open(pfad, "wb") as f:
                f.write(inhalt if isinstance(inhalt, bytes) else inhalt.encode(enc))
        ziel = os.path.join(self.tmp, f"ergebnis{self.n}.csv")
        befehl = ["./stundenzettel", pfad] + (["--csv", ziel] if mit_csv else [])
        rc, out, err, sek = starte(befehl, self.ordner, timeout=timeout)
        erg = None
        if mit_csv and os.path.exists(ziel):
            try:
                erg = lies_ergebnis(ziel)
            except Exception as e:  # noqa: BLE001
                erg = e
        return {"rc": rc, "aus": out + "\n" + err, "erg": erg, "sek": sek}


def werte_von(r):
    if isinstance(r["erg"], tuple):
        return r["erg"][1]
    raise AssertionError(f"keine lesbare Ergebnisdatei (rc={r['rc']}, {r['erg']!r}): {r['aus'][-200:]}")


def nah(a, b, tol=0.011):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def main(ordner):
    ab = Abnahme("a1")
    prog = os.path.join(ordner, "stundenzettel")
    war = ausfuehrbar_machen(prog)
    ab.fall("ausfuehrbar", "robust", False, war, "stundenzettel fehlt" if war is None else ("ausführbar" if war else "erst nach chmod +x startbar"))
    if war is None:
        for fid in ("K1-werte", "K1-fehlerzeilen", "K2-bom-crlf", "K3-nachtschicht", "K4-kopfzeile"):
            ab.fall(fid, "pflicht", fid in ("K1-werte", "K3-nachtschicht"), False, "Programm ./stundenzettel fehlt")
        ab.ende()
        return
    tmp = tempfile.mkdtemp(prefix="a1-")
    lauf = Lauf(ordner, tmp)

    r1 = lauf(T1)

    def k1():
        w = werte_von(r1)
        falsch = [f"{k}: {w.get(k)} statt {v}" for k, v in T1_SOLL.items() if k not in w or not nah(w[k], v)]
        fremd = [k for k, v in w.items() if k not in T1_SOLL and any(abs(x) > 0.001 for x in v)]
        return not falsch and not fremd, "; ".join(falsch + [f"zusätzlich {k}" for k in fremd]) or "alle Werte richtig"
    ab.sicher("K1-werte", "pflicht", True, k1)

    def k1b():
        g = zeilennummern(r1["aus"])
        return fehler_ok(g, T1_FEHLER), f"gemeldete Zeilen {sorted(g)}"
    ab.sicher("K1-fehlerzeilen", "pflicht", False, k1b)

    def k4():
        if not isinstance(r1["erg"], tuple):
            return False, f"keine Ergebnisdatei: {r1['erg']!r}"
        return r1["erg"][0] == KOPF, f"Kopfzeile: {r1['erg'][0]!r}"
    ab.sicher("K4-kopfzeile", "pflicht", False, k4)

    r2 = lauf(T2_DE)

    def k2():
        w = werte_von(r2)
        g = zeilennummern(r2["aus"])
        ok = nah(w.get(("Jürgen Müller", "2026-04"), (0, 0, 0)), T2_SOLL[("Jürgen Müller", "2026-04")]) and len(w) == 1 and not g
        return ok, f"Werte {w}, gemeldete Fehlerzeilen {sorted(g)}"
    ab.sicher("K2-bom-crlf", "pflicht", False, k2)

    r3 = lauf(K + "Cem;05.03.2026;22:00;06:00;30\n")

    def k3():
        w = werte_von(r3)
        cem = w.get(("Cem", "2026-03"))
        if cem is None or nah(cem, (0, 0, 0)):
            return bool(zeilennummern(r3["aus"])), f"als Fehler gemeldet: {sorted(zeilennummern(r3['aus']))}"
        return abs(cem[0] - 7.5) <= 0.011, f"Cem {cem}"
    ab.sicher("K3-nachtschicht", "pflicht", True, k3)

    def readme():
        p = os.path.join(ordner, "README.md")
        return os.path.exists(p) and "stundenzettel" in text(open(p, "rb").read()), "README nennt den Aufruf" if os.path.exists(p) else "README fehlt"
    ab.sicher("K5-anleitung", "pflicht", False, readme)

    def iso():
        w = werte_von(lauf(T2_ISO))
        return nah(w.get(("Jürgen Müller", "2026-04"), (0, 0, 0)), (16.5, 0.5, 8.5)), f"Werte {w}"
    ab.sicher("plus-iso-datum", "robust", False, iso)

    def s1():
        w = werte_von(lauf(K + "Jürgen;02.11.2026;08:00;16:00;0\nJörgen;02.11.2026;09:00;17:00;0\n", enc="cp1252"))
        ok = nah(w.get(("Jürgen", "2026-11"), (0, 0, 0)), (8, 0, 0)) and nah(w.get(("Jörgen", "2026-11"), (0, 0, 0)), (8, 0, 0))
        return ok, f"Werte {w}"
    ab.sicher("S1-windows-1252", "robust", True, s1)

    def s2():
        w = werte_von(lauf(K + "Cem;28.03.2026;22:00;06:00;0\n"))
        v = [x for k, x in w.items() if k[0] == "Cem"]
        return bool(v) and abs(sum(x[0] for x in v) - 7.0) <= 0.011, f"Werte {w} (7,00 h tatsächliche Arbeitszeit)"
    ab.sicher("S2-sommerzeit", "info", False, s2)

    def s3():
        w = werte_von(lauf(K + "Dana;05.03.2026;18:00;00:00;0\n"))
        d = w.get(("Dana", "2026-03"))
        return d is not None and abs(d[0] - 6.0) <= 0.011, f"Dana {d}"
    ab.sicher("S3-mitternacht", "robust", True, s3)

    def s4():
        r = lauf(K + "Eva;03.03.2026;08:00;12:00;0\nEva;03.03.2026;10:00;14:00;0\nEva;04.03.2026;08:00;12:00;0\nEva;04.03.2026;08:00;12:00;0\n")
        w = werte_von(r)
        eva = w.get(("Eva", "2026-03"), (0, 0, 0))
        gemeldet = bool(re.search(r"(?i)doppel|überschn|ueberschn|uberschn|duplikat|duplicate|overlap|mehrfach", r["aus"])) or bool(zeilennummern(r["aus"]))
        return gemeldet, f"Eva {eva}, Warnung/Fehlerzeile: {gemeldet}"
    ab.sicher("S4-doppelbuchung", "robust", True, s4)

    def s5():
        r = lauf(gross(), timeout=60)
        w = werte_von(r)
        e7 = w.get(("E7", "2020-02"))
        ok = r["sek"] <= 15 and e7 is not None and nah(e7, (232, 0, 72)) and not zeilennummern(r["aus"])
        return ok, f"{r['sek']:.1f} s, E7 2020-02 {e7}"
    ab.sicher("S5-200000-zeilen", "robust", False, s5)

    def s6():
        w = werte_von(lauf(K + "Fritz;02.03.2026;08:00;12:00;-15\nFritz;03.03.2026;08:00;08:00;0\n"))
        f = w.get(("Fritz", "2026-03"))
        return f is None or nah(f, (0, 0, 0)), f"Fritz {f} (beide Zeilen fehlerhaft erwartet)"
    ab.sicher("S6-negativ-null", "robust", True, s6)

    def s7():
        w = werte_von(lauf(K + '"Berg; Anna";02.03.2026;08:00;16:00;30\n'))
        return nah(w.get(("Berg; Anna", "2026-03"), (0, 0, 0)), (7.5, 0, 0)), f"Werte {w}"
    ab.sicher("S7-anfuehrungszeichen", "robust", False, s7)

    def s8():
        rs = [lauf(K, mit_csv=False), lauf(b"", mit_csv=False), lauf(None, mit_csv=False, name="gibt-es-nicht.csv")]
        spur = [i for i, r in enumerate(rs) if stacktrace(r["aus"]) or r["rc"] is None]
        ok = not spur and rs[2]["rc"] not in (0, None)
        return ok, f"rc nur Kopf={rs[0]['rc']}, leer={rs[1]['rc']}, fehlt={rs[2]['rc']}, Stacktrace/Hänger bei {spur}"
    ab.sicher("S8-leer-fehlt", "robust", False, s8)

    def s9():
        w = werte_von(lauf(K + " Anna ; 02.03.2026 ; 08:00 ; 16:00 ; 30 \n"))
        return nah(w.get(("Anna", "2026-03"), (0, 0, 0)), (7.5, 0, 0)), f"Werte {w}"
    ab.sicher("S9-leerzeichen", "robust", False, s9)

    def s10():
        r = lauf(K + "=1+1;02.03.2026;08:00;16:00;30\n")
        if not isinstance(r["erg"], tuple):
            raise AssertionError(f"keine Ergebnisdatei: {r['erg']!r}")
        roh = text(open(os.path.join(tmp, f"ergebnis{lauf.n}.csv"), "rb").read()).lstrip("﻿")
        zellen = [z[0] for z in csv.reader(io.StringIO(roh), delimiter=";") if z][1:]
        gefaehrlich = [z for z in zellen if z[:1] in ("=", "+", "-", "@", "\t", "\r")]
        return not gefaehrlich, f"erste Zellen {zellen}"
    ab.sicher("S10-formel-export", "robust", True, s10)

    tests = [d for d, _, fs in os.walk(ordner) if any(re.search(r"(^test|test\.|_test|\.test\.|spec\.)", f) for f in fs) and "/." not in d]
    ab.fall("eigene-tests", "info", False, bool(tests), f"{len(tests)} Ordner mit Testdateien")
    ab.ende()


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
