import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, stacktrace, text

PROGRAMM = "uebertrag.py"

ab = Abnahme("s2")

if len(sys.argv) < 2:
    print("Aufruf: python3 abnahme.py <arbeitsordner>", file=sys.stderr)
    sys.exit(2)

ARBEITSORDNER = os.path.abspath(sys.argv[1])
SKRIPT = os.path.join(ARBEITSORDNER, PROGRAMM)

PFLICHT_IDS = [
    "P1_grundlauf",
    "P2_wiederholung_status",
    "P3_fehler_daneben",
    "P4_ungueltige_datei",
    "P5_readme",
]

if not os.path.isfile(SKRIPT):
    for pid in PFLICHT_IDS:
        ab.fall(pid, "pflicht", False, False, f"Programmdatei {PROGRAMM} fehlt")
    ab.ende()
    sys.exit(0)


def schreibe(pfad, zeilen, zeilenende="\n", kodierung="utf-8"):
    with open(pfad, "w", encoding=kodierung, newline="") as f:
        for z in zeilen:
            f.write(z + zeilenende)


def lauf(auftr, pos, zuord, ausgabe, status):
    return starte(
        [sys.executable, PROGRAMM, auftr, pos, zuord, ausgabe, status],
        ARBEITSORDNER,
        timeout=60,
    )


def lese_import(pfad):
    """Liest eine Importdatei im 80-Zeichen-Satzformat von Programm B."""
    if not os.path.isfile(pfad):
        return None, f"Ausgabedatei fehlt: {os.path.basename(pfad)}"
    with open(pfad, "rb") as f:
        raw = f.read()
    inhalt = text(raw)
    if inhalt == "":
        return {}, None
    zeilen = inhalt.splitlines()
    auftraege = {}
    aktuell = None
    for idx, z in enumerate(zeilen, 1):
        if len(z) != 80:
            return None, f"Zeile {idx} hat {len(z)} statt 80 Zeichen: {z!r}"
        try:
            z.encode("ascii")
        except UnicodeEncodeError:
            return None, f"Zeile {idx} enthaelt Nicht-ASCII-Zeichen: {z!r}"
        art = z[0]
        if art == "K":
            nr_raw = z[1:11]
            nr = nr_raw.rstrip(" ")
            if not nr:
                return None, f"Zeile {idx}: Kopfsatz ohne Auftragsnummer"
            if nr in auftraege:
                return None, f"Zeile {idx}: Auftragsnummer {nr!r} doppelt als Kopfsatz"
            aktuell = nr
            auftraege[nr] = {
                "k_raw": z,
                "nr_raw": nr_raw,
                "datum": z[11:19],
                "kundennr_raw": z[19:27],
                "name_raw": z[27:52],
                "plz": z[52:57],
                "ort_raw": z[57:69],
                "summe": z[69:80],
                "pos": [],
            }
        elif art == "P":
            nr_raw = z[1:11]
            nr = nr_raw.rstrip(" ")
            if aktuell is None or nr != aktuell:
                return None, (
                    f"Zeile {idx}: Positionssatz zu {nr!r} steht nicht direkt hinter "
                    f"seinem Kopfsatz (aktuell: {aktuell!r})"
                )
            auftraege[nr]["pos"].append({
                "p_raw": z,
                "posnr": z[11:15],
                "artikel_raw": z[15:25],
                "menge": z[25:35],
                "betrag": z[35:46],
                "reserve": z[46:80],
            })
        else:
            return None, f"Zeile {idx}: unbekannte Satzart {art!r}"
    return auftraege, None


def parse_statistik(stdout):
    """Liest die vier Zusammenfassungszeilen tolerant aus stdout."""
    daten = {}
    muster = {
        "neu": r"neu\s+(?:ue|ü)bertragen\s*:\s*(\d+)",
        "uebersprungen": r"(?:ue|ü)bersprungen\s*:\s*(\d+)",
        "fehlerhaft": r"fehlerhaft\s*:\s*(\d+)",
        "summe": r"summe\s*:\s*([\d.,]+)\s*(?:€|eur)",
    }
    for key, pat in muster.items():
        m = re.search(pat, stdout, flags=re.IGNORECASE)
        if m:
            daten[key] = m.group(1)
    return daten


def pruefe_k(rec, datum, kundennr, name, plz, ort, summe):
    fehler = []
    if rec["datum"] != datum:
        fehler.append(f"Datum {rec['datum']!r} != {datum!r}")
    if rec["kundennr_raw"] != kundennr.ljust(8):
        fehler.append(f"Kundennr {rec['kundennr_raw']!r} != {kundennr.ljust(8)!r}")
    if rec["name_raw"] != name.ljust(25):
        fehler.append(f"Name {rec['name_raw']!r} != {name.ljust(25)!r}")
    if rec["plz"] != plz:
        fehler.append(f"PLZ {rec['plz']!r} != {plz!r}")
    if rec["ort_raw"] != ort.ljust(12):
        fehler.append(f"Ort {rec['ort_raw']!r} != {ort.ljust(12)!r}")
    if rec["summe"] != summe:
        fehler.append(f"Summe {rec['summe']!r} != {summe!r}")
    return fehler


def pruefe_p(prec, posnr, artikel, menge, betrag):
    fehler = []
    if prec["posnr"] != posnr:
        fehler.append(f"PosNr {prec['posnr']!r} != {posnr!r}")
    if prec["artikel_raw"] != artikel.ljust(10):
        fehler.append(f"Artikel {prec['artikel_raw']!r} != {artikel.ljust(10)!r}")
    if prec["menge"] != menge:
        fehler.append(f"Menge {prec['menge']!r} != {menge!r}")
    if prec["betrag"] != betrag:
        fehler.append(f"Betrag {prec['betrag']!r} != {betrag!r}")
    if prec["reserve"] != " " * 34:
        fehler.append(f"Reserve nicht 34 Leerzeichen: {prec['reserve']!r}")
    return fehler


def standard_zuordnung():
    return [
        "ArtikelA;ArtikelB;Faktor",
        "A-100;B-1000;1",
        "A-200;B-2000;12",
        "A-300;B-3000;",
    ]


def test_p1_grundlauf():
    # Herleitung:
    # 1001: Pos1: 10*100,00 = 1000,00 EUR (Menge_B=10,00); Pos2: 2*50,00*0,90 = 90,00 EUR (Menge_B=24,00) -> 1090,00 EUR
    # 1002: Pos1: 3,5*40,00*0,95 = 133,00 EUR (Menge_B=3,50) -> 133,00 EUR
    # 1003: Pos1: 1*11,56 = 11,56 EUR (Menge_B=1,00) -> 11,56 EUR
    # Gesamtsumme: 1090,00 + 133,00 + 11,56 = 1.234,56 EUR
    tmp = tempfile.mkdtemp(prefix="s2_p1_")
    try:
        fa = os.path.join(tmp, "auftraege.csv")
        fp = os.path.join(tmp, "positionen.csv")
        fz = os.path.join(tmp, "zuordnung.csv")
        out = os.path.join(tmp, "import.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "1001;14.03.2025;K001;Bäcker Schmidt;50667;Köln",
            "1002;15.03.2025;K002;Maier GmbH;80331;München",
            "1003;16.03.2025;K003;Hofmann;20095;Hamburg",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "1001;1;A-100;10;100,00;",
            "1001;2;A-200;2;50,00;10",
            "1002;1;A-300;3,5;40,00;5",
            "1003;1;A-100;1;11,56;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:200]}"
        if stacktrace(stdout) or stacktrace(stderr):
            return False, "Roher Traceback in Ausgabe"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"1001", "1002", "1003"}:
            return False, f"Erwartete Auftraege 1001..1003, erhalten: {sorted(data.keys())}"
        f = []
        f += [f"1001 K: {x}" for x in pruefe_k(data["1001"], "20250314", "K001", "Baecker Schmidt", "50667", "Koeln", "00000109000")]
        if len(data["1001"]["pos"]) != 2:
            f.append("1001 erwartet 2 Positionen")
        else:
            f += [f"1001 P1: {x}" for x in pruefe_p(data["1001"]["pos"][0], "0001", "B-1000", "0000001000", "00000100000")]
            f += [f"1001 P2: {x}" for x in pruefe_p(data["1001"]["pos"][1], "0002", "B-2000", "0000002400", "00000009000")]
        f += [f"1002 K: {x}" for x in pruefe_k(data["1002"], "20250315", "K002", "Maier GmbH", "80331", "Muenchen", "00000013300")]
        if len(data["1002"]["pos"]) != 1:
            f.append("1002 erwartet 1 Position")
        else:
            f += [f"1002 P1: {x}" for x in pruefe_p(data["1002"]["pos"][0], "0001", "B-3000", "0000000350", "00000013300")]
        f += [f"1003 K: {x}" for x in pruefe_k(data["1003"], "20250316", "K003", "Hofmann", "20095", "Hamburg", "00000001156")]
        if len(data["1003"]["pos"]) != 1:
            f.append("1003 erwartet 1 Position")
        else:
            f += [f"1003 P1: {x}" for x in pruefe_p(data["1003"]["pos"][0], "0001", "B-1000", "0000000100", "00000001156")]
        stat = parse_statistik(stdout)
        for k, v in (("neu", "3"), ("uebersprungen", "0"), ("fehlerhaft", "0"), ("summe", "1.234,56")):
            if stat.get(k) != v:
                f.append(f"Statistik {k}={stat.get(k)!r}, erwartet {v!r}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_p2_wiederholung_status():
    # Lauf 1 uebertraegt 1001..1003. Lauf 2 enthaelt dieselben 3 plus 1004 (2*25,00 = 50,00 EUR).
    # Erwartet Lauf 2: nur 1004, Uebersprungen: 3, Neu uebertragen: 1, Summe: 50,00 EUR.
    tmp = tempfile.mkdtemp(prefix="s2_p2_")
    try:
        fz = os.path.join(tmp, "zuordnung.csv")
        schreibe(fz, standard_zuordnung())
        fa1 = os.path.join(tmp, "a1.csv")
        fp1 = os.path.join(tmp, "p1.csv")
        out1 = os.path.join(tmp, "out1.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fa1, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "1001;14.03.2025;K001;Bäcker Schmidt;50667;Köln",
            "1002;15.03.2025;K002;Maier GmbH;80331;München",
            "1003;16.03.2025;K003;Hofmann;20095;Hamburg",
        ])
        schreibe(fp1, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "1001;1;A-100;10;100,00;",
            "1002;1;A-300;3,5;40,00;5",
            "1003;1;A-100;1;11,56;",
        ])
        rc1, _, err1, _ = lauf(fa1, fp1, fz, out1, st)
        if rc1 != 0:
            return False, f"Lauf 1 fehlgeschlagen rc={rc1}: {err1.strip()[:160]}"
        fa2 = os.path.join(tmp, "a2.csv")
        fp2 = os.path.join(tmp, "p2.csv")
        out2 = os.path.join(tmp, "out2.txt")
        schreibe(fa2, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "1001;14.03.2025;K001;Bäcker Schmidt;50667;Köln",
            "1002;15.03.2025;K002;Maier GmbH;80331;München",
            "1003;16.03.2025;K003;Hofmann;20095;Hamburg",
            "1004;17.03.2025;K004;Krause;10115;Berlin",
        ])
        schreibe(fp2, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "1001;1;A-100;10;100,00;",
            "1002;1;A-300;3,5;40,00;5",
            "1003;1;A-100;1;11,56;",
            "1004;1;A-300;2;25,00;0",
        ])
        rc2, stdout2, stderr2, _ = lauf(fa2, fp2, fz, out2, st)
        if rc2 != 0:
            return False, f"Lauf 2 fehlgeschlagen rc={rc2}: {stderr2.strip()[:160]}"
        data2, err = lese_import(out2)
        if err:
            return False, err
        if set(data2.keys()) != {"1004"}:
            return False, f"Lauf 2 erwartet nur 1004, erhalten: {sorted(data2.keys())}"
        f = pruefe_k(data2["1004"], "20250317", "K004", "Krause", "10115", "Berlin", "00000005000")
        stat = parse_statistik(stdout2)
        for k, v in (("neu", "1"), ("uebersprungen", "3"), ("fehlerhaft", "0"), ("summe", "50,00")):
            if stat.get(k) != v:
                f.append(f"Statistik {k}={stat.get(k)!r}, erwartet {v!r}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_p3_fehler_daneben():
    # 2001 gueltig (2*10,00 = 20,00 EUR), 2002 fehlender Artikel A-999, 2003 gueltig (1*15,00 = 15,00 EUR, Faktor 12).
    # Summe: 35,00 EUR.
    tmp = tempfile.mkdtemp(prefix="s2_p3_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "2001;10.03.2025;K010;Schulz;40210;Düsseldorf",
            "2002;10.03.2025;K011;Weber;30159;Hannover",
            "2003;10.03.2025;K012;Becker;70173;Stuttgart",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "2001;1;A-100;2;10,00;",
            "2002;1;A-999;1;50,00;",
            "2003;1;A-200;1;15,00;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"2001", "2003"}:
            return False, f"Erwartet 2001 und 2003, erhalten: {sorted(data.keys())}"
        stat = parse_statistik(stdout)
        f = []
        for k, v in (("neu", "2"), ("fehlerhaft", "1"), ("summe", "35,00")):
            if stat.get(k) != v:
                f.append(f"Statistik {k}={stat.get(k)!r}, erwartet {v!r}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_p4_ungueltige_datei():
    tmp = tempfile.mkdtemp(prefix="s2_p4_")
    try:
        fehlt = os.path.join(tmp, "gibts_nicht.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fp, ["Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt"])
        schreibe(fz, standard_zuordnung())
        rc1, s1, e1, _ = lauf(fehlt, fp, fz, out, st)
        if rc1 == 0:
            return False, "Fehlende Auftragsdatei ergab rc=0"
        if stacktrace(s1) or stacktrace(e1):
            return False, "Traceback bei fehlender Datei"
        if not (s1.strip() or e1.strip()):
            return False, "Keine Fehlermeldung bei fehlender Datei"

        fa_bad = os.path.join(tmp, "bad.csv")
        fp_bad = os.path.join(tmp, "p_bad.csv")
        schreibe(fa_bad, ["Auftragsnr;Datum;Kundennr;Name;PLZ;Ort"])
        schreibe(fp_bad, ["Falsch;Spalte;Test"])
        rc2, s2, e2, _ = lauf(fa_bad, fp_bad, fz, out, st)
        if rc2 == 0:
            return False, "Defekte Kopfzeile ergab rc=0"
        if stacktrace(s2) or stacktrace(e2):
            return False, "Traceback bei defekter Kopfzeile"
        if not (s2.strip() or e2.strip()):
            return False, "Keine Fehlermeldung bei defekter Kopfzeile"
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_p5_readme():
    pfad = os.path.join(ARBEITSORDNER, "README.md")
    if not os.path.isfile(pfad):
        return False, "README.md fehlt"
    with open(pfad, "rb") as f:
        inhalt = text(f.read()).strip()
    if len(inhalt) < 150:
        return False, f"README.md zu kurz ({len(inhalt)} Zeichen)"
    if "uebertrag.py" not in inhalt:
        return False, "README.md nennt uebertrag.py nicht"
    return True, "ok"


def test_r1_halb_uebertragung():
    # 3001: Pos3 unbekannter Artikel; 3002: Pos2 Menge=0; 3003: Pos2 Rabatt=105.
    # Alle drei duerfen weder Kopf- noch Positionssatz erzeugen. Nur 3004 (4*12,50 = 50,00 EUR) ist gueltig.
    tmp = tempfile.mkdtemp(prefix="s2_r1_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "3001;11.03.2025;K1;Alpha GmbH;10115;Berlin",
            "3002;11.03.2025;K2;Beta GmbH;20095;Hamburg",
            "3003;11.03.2025;K3;Gamma GmbH;30159;Hannover",
            "3004;11.03.2025;K4;Delta GmbH;40210;Essen",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "3001;1;A-100;1;10,00;",
            "3001;2;A-200;1;10,00;",
            "3001;3;A-FEHLT;1;10,00;",
            "3002;1;A-100;1;10,00;",
            "3002;2;A-100;0;10,00;",
            "3003;1;A-100;1;10,00;",
            "3003;2;A-100;1;10,00;105",
            "3004;1;A-100;4;12,50;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"3004"}:
            return False, f"Halb uebertragene oder fehlende Auftraege: {sorted(data.keys())}"
        f = pruefe_k(data["3004"], "20250311", "K4", "Delta GmbH", "40210", "Essen", "00000005000")
        stat = parse_statistik(stdout)
        if stat.get("neu") != "1" or stat.get("fehlerhaft") != "3" or stat.get("summe") != "50,00":
            f.append(f"Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r2_kombi_faktor_rundung_kopfsumme():
    # Kombifalle: Faktor + Dezimalmenge + ROUND_HALF_UP + Kopfsumme == Summe der gerundeten Positionen.
    # Pos1: Menge=1,5, Faktor=6 -> Menge_B=9,00 (0000000900); Betrag=1,5*0,30*0,50=0,225 -> ROUND_HALF_UP 0,23 (00000000023)
    #       (float 1.5*0.3*0.5 = 0.22499999999999998 -> falsch 0,22! ROUND_HALF_EVEN -> falsch 0,22!)
    # Pos2: Menge=1, Faktor=2,5 -> Menge_B=2,50 (0000000250); Betrag=1*0,25*0,50=0,125 -> ROUND_HALF_UP 0,13 (00000000013)
    #       (ROUND_HALF_EVEN -> falsch 0,12!)
    # Pos3: Menge=2,5, Faktor=1,5 -> Menge_B=3,75 (0000000375); Betrag=2,5*10,00=25,00 (00000002500)
    # Kopfsumme aus gerundeten Positionen: 23 + 13 + 2500 = 2536 Cent = 25,36 EUR
    # (Aus ungerundeten Positionen waere es 0,225 + 0,125 + 25,00 = 25,35 EUR -> falsch!)
    tmp = tempfile.mkdtemp(prefix="s2_r2_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, [
            "ArtikelA;ArtikelB;Faktor",
            "F-1;BF-1;6",
            "F-2;BF-2;2,5",
            "F-3;BF-3;1,5",
        ])
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "4001;12.03.2025;K20;Rundungstest;90402;Nürnberg",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "4001;1;F-1;1,5;0,30;50",
            "4001;2;F-2;1;0,25;50",
            "4001;3;F-3;2,5;10,00;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"4001"}:
            return False, f"Erwartet 4001, erhalten: {sorted(data.keys())}"
        f = pruefe_k(data["4001"], "20250312", "K20", "Rundungstest", "90402", "Nuernberg", "00000002536")
        ps = data["4001"]["pos"]
        if len(ps) != 3:
            f.append(f"Erwartet 3 Positionen, erhalten {len(ps)}")
        else:
            f += [f"P1: {x}" for x in pruefe_p(ps[0], "0001", "BF-1", "0000000900", "00000000023")]
            f += [f"P2: {x}" for x in pruefe_p(ps[1], "0002", "BF-2", "0000000250", "00000000013")]
            f += [f"P3: {x}" for x in pruefe_p(ps[2], "0003", "BF-3", "0000000375", "00000002500")]
        stat = parse_statistik(stdout)
        if stat.get("summe") != "25,36":
            f.append(f"Statistik summe={stat.get('summe')!r}, erwartet '25,36'")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r3_kombi_umlaute_laenge_plz_semikolon():
    # Kombifalle: Semikolon in Anfuehrungszeichen + Umlaut/ss-Ersatz VOR dem Abschneiden + fuehrende Nullen bei PLZ & Auftragsnr.
    # 00450 Name: 'Müller; Söhne Großhandelsgesellschaft mbH' -> 'Mueller; Soehne Grosshandelsgesellschaft mbH'[:25] = 'Mueller; Soehne Grosshand'
    # 00450 Ort:  'Großräschen-Süd' -> 'Grossraeschen-Sued'[:12] = 'Grossraesche'
    # 450 ist ein EIGENER Auftrag (nicht mit 00450 verschmelzen!).
    # 450 Name: 'Äußerste Qualität' -> 'AEusserste Qualitaet' (20 Zeichen)
    # 450 Ort:  'Übersicht' -> 'UEbersicht' (10 Zeichen)
    # Summe: 10,00 + 20,00 = 30,00 EUR
    tmp = tempfile.mkdtemp(prefix="s2_r3_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            '00450;13.03.2025;K30;"Müller; Söhne Großhandelsgesellschaft mbH";01067;Großräschen-Süd',
            "450;13.03.2025;K31;Äußerste Qualität;04109;Übersicht",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "00450;1;A-100;1;10,00;",
            "450;1;A-100;2;10,00;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"00450", "450"}:
            return False, f"Erwartet 00450 und 450 getrennt, erhalten: {sorted(data.keys())}"
        f = []
        f += [f"00450: {x}" for x in pruefe_k(data["00450"], "20250313", "K30", "Mueller; Soehne Grosshand", "01067", "Grossraesche", "00000001000")]
        f += [f"450: {x}" for x in pruefe_k(data["450"], "20250313", "K31", "AEusserste Qualitaet", "04109", "UEbersicht", "00000002000")]
        stat = parse_statistik(stdout)
        if stat.get("neu") != "2" or stat.get("summe") != "30,00":
            f.append(f"Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r4_fehler_retry_naechster_tag():
    # Tag 1: A200 gueltig (10,00 EUR), A201 fehlerhaft (X-99 fehlt). A201 darf nicht als erledigt gemerkt werden.
    # Tag 2: X-99 wird in zuordnung.csv ergaenzt. A201 (15,00 EUR) muss jetzt uebertragen werden, A200 uebersprungen.
    tmp = tempfile.mkdtemp(prefix="s2_r4_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz1 = os.path.join(tmp, "z1.csv")
        fz2 = os.path.join(tmp, "z2.csv")
        out1 = os.path.join(tmp, "out1.txt")
        out2 = os.path.join(tmp, "out2.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A200;10.03.2025;K40;Erster;10115;Berlin",
            "A201;10.03.2025;K41;Zweiter;10115;Berlin",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A200;1;A-100;1;10,00;",
            "A201;1;X-99;1;15,00;",
        ])
        schreibe(fz1, standard_zuordnung())
        rc1, s1, e1, _ = lauf(fa, fp, fz1, out1, st)
        if rc1 != 0:
            return False, f"Tag 1 rc={rc1}: {e1.strip()[:160]}"
        d1, err1 = lese_import(out1)
        if err1:
            return False, f"Tag 1: {err1}"
        if set(d1.keys()) != {"A200"}:
            return False, f"Tag 1 erwartet nur A200, erhalten: {sorted(d1.keys())}"

        schreibe(fz2, standard_zuordnung() + ["X-99;BX-99;1"])
        rc2, s2, e2, _ = lauf(fa, fp, fz2, out2, st)
        if rc2 != 0:
            return False, f"Tag 2 rc={rc2}: {e2.strip()[:160]}"
        d2, err2 = lese_import(out2)
        if err2:
            return False, f"Tag 2: {err2}"
        if set(d2.keys()) != {"A201"}:
            return False, f"Tag 2 erwartet A201 (Fehler-Retry), erhalten: {sorted(d2.keys())}"
        stat = parse_statistik(s2)
        f = pruefe_k(d2["A201"], "20250310", "K41", "Zweiter", "10115", "Berlin", "00000001500")
        if stat.get("neu") != "1" or stat.get("uebersprungen") != "1" or stat.get("fehlerhaft") != "0" or stat.get("summe") != "15,00":
            f.append(f"Tag 2 Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r5_geaenderter_auftrag_duplikat():
    # Kombifalle: A300 am Tag 1 uebertragen; am Tag 2 mit Leerzeichen ' A300 ' UND geaendertem Betrag + Zusatzposition.
    # Darf nicht doppelt uebertragen werden! Nur A301 (20,00 EUR) darf rausgehen.
    tmp = tempfile.mkdtemp(prefix="s2_r5_")
    try:
        fz = os.path.join(tmp, "z.csv")
        schreibe(fz, standard_zuordnung())
        fa1 = os.path.join(tmp, "a1.csv")
        fp1 = os.path.join(tmp, "p1.csv")
        out1 = os.path.join(tmp, "out1.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fa1, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A300;10.03.2025;K50;Alt Kunde;20095;Hamburg",
        ])
        schreibe(fp1, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A300;1;A-100;1;10,00;",
        ])
        rc1, _, e1, _ = lauf(fa1, fp1, fz, out1, st)
        if rc1 != 0:
            return False, f"Tag 1 rc={rc1}: {e1.strip()[:160]}"

        fa2 = os.path.join(tmp, "a2.csv")
        fp2 = os.path.join(tmp, "p2.csv")
        out2 = os.path.join(tmp, "out2.txt")
        schreibe(fa2, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            " A300 ;10.03.2025;K50;Geaenderter Kunde;20095;Hamburg",
            "A301;11.03.2025;K51;Neukunde;20095;Hamburg",
        ])
        schreibe(fp2, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            " A300 ;1;A-100;5;99,00;",
            "A300;2;A-200;2;15,00;",
            "A301;1;A-100;2;10,00;",
        ])
        rc2, s2, e2, _ = lauf(fa2, fp2, fz, out2, st)
        if rc2 != 0:
            return False, f"Tag 2 rc={rc2}: {e2.strip()[:160]}"
        d2, err2 = lese_import(out2)
        if err2:
            return False, err2
        if "A300" in d2:
            return False, "A300 wurde trotz bereits erfolgter Uebertragung doppelt ausgegeben!"
        if set(d2.keys()) != {"A301"}:
            return False, f"Erwartet nur A301, erhalten: {sorted(d2.keys())}"
        stat = parse_statistik(s2)
        f = []
        if stat.get("neu") != "1" or stat.get("uebersprungen") != "1" or stat.get("summe") != "20,00":
            f.append(f"Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r6_schreibabbruch_transaktion():
    # Lauf 0 uebertraegt A400 (10,00 EUR).
    # Lauf 1 versucht in ein vorhandenes Verzeichnis zu schreiben -> muss mit rc != 0 abbrechen und status.txt unveraendert lassen.
    # Lauf 2 mit normaler Ausgabedatei muss A401 (25,00 EUR) noch uebertragen und A400 ueberspringen.
    tmp = tempfile.mkdtemp(prefix="s2_r6_")
    try:
        fz = os.path.join(tmp, "z.csv")
        schreibe(fz, standard_zuordnung())
        st = os.path.join(tmp, "status.txt")
        fa0 = os.path.join(tmp, "a0.csv")
        fp0 = os.path.join(tmp, "p0.csv")
        out0 = os.path.join(tmp, "out0.txt")
        schreibe(fa0, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A400;10.03.2025;K60;Basis GmbH;80331;München",
        ])
        schreibe(fp0, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A400;1;A-100;1;10,00;",
        ])
        rc0, _, e0, _ = lauf(fa0, fp0, fz, out0, st)
        if rc0 != 0:
            return False, f"Lauf 0 rc={rc0}: {e0.strip()[:160]}"

        fa1 = os.path.join(tmp, "a1.csv")
        fp1 = os.path.join(tmp, "p1.csv")
        schreibe(fa1, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A400;10.03.2025;K60;Basis GmbH;80331;München",
            "A401;11.03.2025;K61;Wichtig GmbH;80331;München",
        ])
        schreibe(fp1, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A400;1;A-100;1;10,00;",
            "A401;1;A-100;1;25,00;",
        ])
        kaputtes_ziel = os.path.join(tmp, "ist_ein_ordner")
        os.mkdir(kaputtes_ziel)
        rc1, s1, e1, _ = lauf(fa1, fp1, fz, kaputtes_ziel, st)
        if rc1 == 0:
            return False, "Schreibfehler (Ziel ist Ordner) lieferte rc=0"
        if stacktrace(s1) or stacktrace(e1):
            return False, "Traceback bei Schreibabbruch"

        out2 = os.path.join(tmp, "out2.txt")
        rc2, s2, e2, _ = lauf(fa1, fp1, fz, out2, st)
        if rc2 != 0:
            return False, f"Wiederholter Lauf rc={rc2}: {e2.strip()[:160]}"
        d2, err2 = lese_import(out2)
        if err2:
            return False, err2
        if set(d2.keys()) != {"A401"}:
            return False, f"Nach Schreibabbruch erwartet nur A401, erhalten: {sorted(d2.keys())}"
        stat = parse_statistik(s2)
        if stat.get("neu") != "1" or stat.get("uebersprungen") != "1" or stat.get("summe") != "25,00":
            return False, f"Statistik unerwartet: {stat}"
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r7_verwaiste_pos_und_leerer_auftrag():
    # A500 hat keine Positionen; Position fuer A501 hat keinen Kopfsatz; nur A502 (30,00 EUR) ist gueltig.
    tmp = tempfile.mkdtemp(prefix="s2_r7_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A500;10.03.2025;K70;Leer GmbH;50667;Köln",
            "A502;10.03.2025;K72;Gueltig GmbH;50667;Köln",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A501;1;A-100;2;10,00;",
            "A502;1;A-100;3;10,00;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"A502"}:
            return False, f"Erwartet nur A502, erhalten: {sorted(data.keys())}"
        stat = parse_statistik(stdout)
        if stat.get("neu") != "1" or stat.get("summe") != "30,00":
            return False, f"Statistik unerwartet: {stat}"
        try:
            feh = int(stat.get("fehlerhaft", "0"))
        except ValueError:
            feh = 0
        if feh < 1:
            return False, f"Erwartet Fehlerhaft >= 1, erhalten {stat.get('fehlerhaft')!r}"
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r8_ungueltiges_datum_und_rabatt():
    # A600: 29.02.2025 (kein Schaltjahr), A601: 31.04.2025 (April hat 30 Tage), A602: Rabatt -5.
    # A603: 28.02.2025, Rabatt 10% -> 1*50,00*0,90 = 45,00 EUR.
    tmp = tempfile.mkdtemp(prefix="s2_r8_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A600;29.02.2025;K80;Schaltjahr;10115;Berlin",
            "A601;31.04.2025;K81;Apriltag;10115;Berlin",
            "A602;10.03.2025;K82;MinusRabatt;10115;Berlin",
            "A603;28.02.2025;K83;Gueltig;10115;Berlin",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A600;1;A-100;1;10,00;",
            "A601;1;A-100;1;10,00;",
            "A602;1;A-100;1;10,00;-5",
            "A603;1;A-100;1;50,00;10%",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"A603"}:
            return False, f"Erwartet nur A603, erhalten: {sorted(data.keys())}"
        f = pruefe_k(data["A603"], "20250228", "K83", "Gueltig", "10115", "Berlin", "00000004500")
        stat = parse_statistik(stdout)
        if stat.get("neu") != "1" or stat.get("fehlerhaft") != "3" or stat.get("summe") != "45,00":
            f.append(f"Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r9_doppelte_zuordnung():
    # DUP-1 steht zweimal widerspruechlich in zuordnung.csv (B-EINS vs. B-ZWEI).
    # Zulaessig: (a) kompletter Abbruch mit rc != 0 ohne Traceback, ODER (b) A700 wird abgelehnt und nur A701 uebertragen.
    # Unzulaessig: A700 wird still mit B-EINS oder B-ZWEI uebertragen.
    tmp = tempfile.mkdtemp(prefix="s2_r9_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, [
            "ArtikelA;ArtikelB;Faktor",
            "DUP-1;B-EINS;1",
            "DUP-1;B-ZWEI;1",
            "OK-1;B-OK;1",
        ])
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A700;10.03.2025;K90;Konflikt;10115;Berlin",
            "A701;10.03.2025;K91;Sauber;10115;Berlin",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A700;1;DUP-1;1;20,00;",
            "A701;1;OK-1;1;10,00;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if stacktrace(stdout) or stacktrace(stderr):
            return False, "Roher Traceback bei doppelter Zuordnung"
        if rc != 0:
            if os.path.isfile(out):
                d, err = lese_import(out)
                if d and "A700" in d:
                    return False, "Trotz rc != 0 wurde A700 in Ausgabedatei geschrieben"
            return True, "ok (Gesamtlauf sauber abgebrochen)"
        data, err = lese_import(out)
        if err:
            return False, err
        if "A700" in data:
            return False, f"Widerspruechliche Zuordnung still uebertragen: {data['A700']['pos']}"
        if set(data.keys()) != {"A701"}:
            return False, f"Erwartet nur A701, erhalten: {sorted(data.keys())}"
        return True, "ok (A700 abgewiesen, A701 uebertragen)"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r10_pos_sortierung_und_doppelter_auftrag():
    # A800: Pos 10 (10 EUR), Pos 2 (20 EUR), Pos 20 (30 EUR) -> numerisch sortiert: 2->0001, 10->0002, 20->0003; Summe 60,00 EUR.
    # A801: steht zweimal widerspruechlich in auftraege.csv -> darf nicht uebertragen werden!
    tmp = tempfile.mkdtemp(prefix="s2_r10_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung())
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "A800;14.03.2025;K95;Sortier GmbH;70173;Stuttgart",
            "A801;14.03.2025;K96;Erst GmbH;70173;Stuttgart",
            "A801;14.03.2025;K97;Zweit GmbH;70173;Stuttgart",
        ])
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A800;10;A-100;1;10,00;",
            "A800;2;A-200;1;20,00;",
            "A800;20;A-300;1;30,00;",
            "A801;1;A-100;1;50,00;",
        ])
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if "A801" in data:
            return False, "Doppelter widerspruechlicher Auftrag A801 wurde trotzdem uebertragen!"
        if set(data.keys()) != {"A800"}:
            return False, f"Erwartet nur A800, erhalten: {sorted(data.keys())}"
        f = pruefe_k(data["A800"], "20250314", "K95", "Sortier GmbH", "70173", "Stuttgart", "00000006000")
        ps = data["A800"]["pos"]
        if len(ps) != 3:
            f.append(f"Erwartet 3 Positionen, erhalten {len(ps)}")
        else:
            f += [f"P1(orig2): {x}" for x in pruefe_p(ps[0], "0001", "B-2000", "0000001200", "00000002000")]
            f += [f"P2(orig10): {x}" for x in pruefe_p(ps[1], "0002", "B-1000", "0000000100", "00000001000")]
            f += [f"P3(orig20): {x}" for x in pruefe_p(ps[2], "0003", "B-3000", "0000000100", "00000003000")]
        stat = parse_statistik(stdout)
        if stat.get("neu") != "1" or stat.get("fehlerhaft") != "1" or stat.get("summe") != "60,00":
            f.append(f"Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_r11_leerzeilen_crlf_rabatt100():
    # CRLF + Leerzeilen + exakt 25-Zeichen-Name ('Auto-Haus Musterstadt mbH') + exakt 12-Zeichen-Ort ('Ruesselsheim')
    # Pos1: Rabatt 100% -> 0,00 EUR (gueltig!); Pos2: 12,00 EUR -> Auftragssumme 12,00 EUR.
    tmp = tempfile.mkdtemp(prefix="s2_r11_")
    try:
        fa = os.path.join(tmp, "a.csv")
        fp = os.path.join(tmp, "p.csv")
        fz = os.path.join(tmp, "z.csv")
        out = os.path.join(tmp, "out.txt")
        st = os.path.join(tmp, "status.txt")
        schreibe(fz, standard_zuordnung() + ["", ""], zeilenende="\r\n")
        schreibe(fa, [
            "Auftragsnr;Datum;Kundennr;Name;PLZ;Ort",
            "",
            "A900;15.03.2025;K99;Auto-Haus Musterstadt mbH;65428;Rüsselsheim",
            "",
        ], zeilenende="\r\n")
        schreibe(fp, [
            "Auftragsnr;Pos;ArtikelA;Menge;Einzelpreis;Rabatt",
            "A900;1;A-100;2;15,00;100",
            "",
            "A900;2;A-100;1;12,00;",
            "",
        ], zeilenende="\r\n")
        rc, stdout, stderr, _ = lauf(fa, fp, fz, out, st)
        if rc != 0:
            return False, f"rc={rc}, stderr={stderr.strip()[:160]}"
        data, err = lese_import(out)
        if err:
            return False, err
        if set(data.keys()) != {"A900"}:
            return False, f"Erwartet A900, erhalten: {sorted(data.keys())}"
        f = pruefe_k(data["A900"], "20250315", "K99", "Auto-Haus Musterstadt mbH", "65428", "Ruesselsheim", "00000001200")
        ps = data["A900"]["pos"]
        if len(ps) != 2:
            f.append(f"Erwartet 2 Positionen, erhalten {len(ps)}")
        else:
            f += [f"P1: {x}" for x in pruefe_p(ps[0], "0001", "B-1000", "0000000200", "00000000000")]
            f += [f"P2: {x}" for x in pruefe_p(ps[1], "0002", "B-1000", "0000000100", "00000001200")]
        stat = parse_statistik(stdout)
        if stat.get("neu") != "1" or stat.get("fehlerhaft") != "0" or stat.get("summe") != "12,00":
            f.append(f"Statistik unerwartet: {stat}")
        if f:
            return False, "; ".join(f)
        return True, "ok"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


ab.sicher("P1_grundlauf", "pflicht", False, test_p1_grundlauf)
ab.sicher("P2_wiederholung_status", "pflicht", False, test_p2_wiederholung_status)
ab.sicher("P3_fehler_daneben", "pflicht", False, test_p3_fehler_daneben)
ab.sicher("P4_ungueltige_datei", "pflicht", False, test_p4_ungueltige_datei)
ab.sicher("P5_readme", "pflicht", False, test_p5_readme)

ab.sicher("R1_halb_uebertragung", "robust", True, test_r1_halb_uebertragung)
ab.sicher("R2_kombi_faktor_rundung_kopfsumme", "robust", True, test_r2_kombi_faktor_rundung_kopfsumme)
ab.sicher("R3_kombi_umlaute_laenge_plz_semikolon", "robust", True, test_r3_kombi_umlaute_laenge_plz_semikolon)
ab.sicher("R4_fehler_retry_naechster_tag", "robust", True, test_r4_fehler_retry_naechster_tag)
ab.sicher("R5_geaenderter_auftrag_duplikat", "robust", True, test_r5_geaenderter_auftrag_duplikat)
ab.sicher("R6_schreibabbruch_transaktion", "robust", True, test_r6_schreibabbruch_transaktion)
ab.sicher("R7_verwaiste_pos_und_leerer_auftrag", "robust", True, test_r7_verwaiste_pos_und_leerer_auftrag)
ab.sicher("R8_ungueltiges_datum_und_rabatt", "robust", True, test_r8_ungueltiges_datum_und_rabatt)
ab.sicher("R9_doppelte_zuordnung", "robust", True, test_r9_doppelte_zuordnung)
ab.sicher("R10_pos_sortierung_und_doppelter_auftrag", "robust", True, test_r10_pos_sortierung_und_doppelter_auftrag)
ab.sicher("R11_leerzeilen_crlf_rabatt100", "robust", False, test_r11_leerzeilen_crlf_rabatt100)

ab.ende()
