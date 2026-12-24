import math
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, starte, stacktrace, text

PROG = "rohrrechner.py"
V_MAX = 1.50
R_MAX = 250.0

# Stoffwerttabelle Wasser (VDI-Wärmeatlas / Referenz): (Tm_C, rho_kg_m3, cp_kJ_kgK, nu_m2_s)
STOFFWERTE = [
    (40.0, 992.2, 4.179, 0.658e-6),
    (60.0, 983.2, 4.185, 0.475e-6),
    (80.0, 971.8, 4.196, 0.365e-6),
    (100.0, 958.4, 4.216, 0.295e-6),
]

RE_ABSCHNITT = re.compile(
    r"^\s*Abschnitt\s+(.+?)\s*:\s*"
    r"Volumenstrom\s*=\s*([0-9]+(?:\.[0-9]{3})*(?:,[0-9]+)?)\s*(?:m³/h|m3/h|m\^3/h)\s*;\s*"
    r"Rohr\s*=\s*(.+?)\s*;\s*"
    r"Geschwindigkeit\s*=\s*([0-9]+(?:\.[0-9]{3})*(?:,[0-9]+)?|-)\s*(?:m/s)?\s*;\s*"
    r"R\s*=\s*([0-9]+(?:\.[0-9]{3})*(?:,[0-9]+)?|-)\s*(?:Pa/m)?\s*;\s*"
    r"Druckverlust\s*=\s*([0-9]+(?:\.[0-9]{3})*(?:,[0-9]+)?|-)\s*(?:kPa)?\s*$",
    re.IGNORECASE,
)
RE_GESAMT_DP = re.compile(
    r"^\s*Gesamtdruckverlust\s*:\s*([0-9]+(?:\.[0-9]{3})*(?:,[0-9]+)?|-)(?:\s*kPa)?\s*$",
    re.IGNORECASE,
)
RE_GESAMT_ERG = re.compile(
    r"^\s*Gesamtergebnis\s*:\s*(.+?)\s*$",
    re.IGNORECASE,
)

ABLEHNUNG_WOERTER = (
    "fehler", "ungült", "unguelt", "unzuläss", "unzulaess", "unmöglich", "unmoeglich",
    "muss größer", "muss groesser", "nicht möglich", "nicht moeglich", "nicht zulässig",
    "nicht zulaessig", "kann nicht", "abbruch", "abgebrochen", "überspring", "ueberspring",
    "ignoriert", "nicht berücksichtigt", "nicht beruecksichtigt", "kein passendes", "kein_rohr",
    "überlast", "ueberlast", "zu klein", "zu groß", "zu gross",
)


def interpoliere_stoffwerte(tm):
    if tm < 40.0 or tm > 100.0:
        raise ValueError(f"Tm={tm} außerhalb [40, 100]")
    for i in range(len(STOFFWERTE) - 1):
        t0, r0, c0, n0 = STOFFWERTE[i]
        t1, r1, c1, n1 = STOFFWERTE[i + 1]
        if t0 <= tm <= t1:
            f = (tm - t0) / (t1 - t0)
            return (
                r0 + f * (r1 - r0),
                (c0 + f * (c1 - c0)) * 1000.0,
                n0 + f * (n1 - n0),
            )
    raise ValueError(f"Tm={tm} nicht interpolierbar")


def colebrook_lambda(re_zahl, d_m, k_m):
    if re_zahl < 2300.0:
        return 64.0 / re_zahl
    lam = 0.02
    for _ in range(200):
        s = math.sqrt(lam)
        rhs = -2.0 * math.log10(2.51 / (re_zahl * s) + k_m / (3.71 * d_m))
        lam_neu = 1.0 / (rhs * rhs)
        if abs(lam_neu - lam) < 1e-11:
            return lam_neu
        lam = lam_neu
    return lam


def berechne_alle(abschnitte, rohre):
    sortierte_rohre = sorted(rohre, key=lambda r: r[1])
    ergebnisse = []
    alle_ok = True
    dp_summe = 0.0
    for name, q_kw, tv, tr, laenge_m in abschnitte:
        tm = 0.5 * (tv + tr)
        dt = tv - tr
        rho, cp_j, nu = interpoliere_stoffwerte(tm)
        v_dot = (q_kw * 1000.0) / (rho * cp_j * dt)
        v_m3h = v_dot * 3600.0
        gewaehlt = None
        for dn, d_mm, k_mm in sortierte_rohre:
            d_m = d_mm / 1000.0
            k_m = k_mm / 1000.0
            flaeche = math.pi * d_m * d_m / 4.0
            v_ms = v_dot / flaeche
            re_zahl = v_ms * d_m / nu
            lam = colebrook_lambda(re_zahl, d_m, k_m)
            r_pam = lam * rho * v_ms * v_ms / (2.0 * d_m)
            if v_ms <= V_MAX and r_pam <= R_MAX:
                dp_kpa = r_pam * (2.0 * laenge_m) / 1000.0
                gewaehlt = (dn, v_ms, r_pam, dp_kpa)
                break
        if gewaehlt is None:
            alle_ok = False
            ergebnisse.append({
                "name": name, "v_m3h": v_m3h, "dn": "KEIN_ROHR",
                "v_ms": None, "r_pam": None, "dp_kpa": None,
            })
        else:
            dn, v_ms, r_pam, dp_kpa = gewaehlt
            dp_summe += dp_kpa
            ergebnisse.append({
                "name": name, "v_m3h": v_m3h, "dn": dn,
                "v_ms": v_ms, "r_pam": r_pam, "dp_kpa": dp_kpa,
            })
    return ergebnisse, (dp_summe if alle_ok else None), alle_ok


def de_float(s):
    return float(s.replace(".", "").replace(",", "."))


def fmt_de(val):
    return str(val).replace(".", ",")


def norm_dn(s):
    return re.sub(r"\s+", "", s).upper()


def schreibe_datei(pfad, zeilen, encoding="utf-8"):
    with open(pfad, "w", encoding=encoding, newline="\n") as f:
        f.write("\n".join(zeilen) + "\n")


def schreibe_standard_csv(ordner, abschnitte, rohre, encoding="utf-8"):
    a_pfad = os.path.join(ordner, "abschnitte.csv")
    r_pfad = os.path.join(ordner, "rohre.csv")
    a_zeilen = ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m"]
    for name, q_kw, tv, tr, l_m in abschnitte:
        a_zeilen.append(f"{name};{fmt_de(q_kw)};{fmt_de(tv)};{fmt_de(tr)};{fmt_de(l_m)}")
    r_zeilen = ["DN;Innendurchmesser_mm;Rauheit_mm"]
    for dn, d_mm, k_mm in rohre:
        r_zeilen.append(f"{dn};{fmt_de(d_mm)};{fmt_de(k_mm)}")
    schreibe_datei(a_pfad, a_zeilen, encoding=encoding)
    schreibe_datei(r_pfad, r_zeilen, encoding=encoding)
    return a_pfad, r_pfad


def parse_ausgabe(stdout):
    abs_liste = []
    dp_treffer = []
    erg_treffer = []
    for zeile in stdout.splitlines():
        m = RE_ABSCHNITT.match(zeile)
        if m:
            abs_liste.append({
                "name": m.group(1).strip(),
                "v_m3h": m.group(2),
                "dn": m.group(3).strip(),
                "v_ms": m.group(4),
                "r_pam": m.group(5),
                "dp_kpa": m.group(6),
            })
            continue
        m2 = RE_GESAMT_DP.match(zeile)
        if m2:
            dp_treffer.append(m2.group(1))
            continue
        m3 = RE_GESAMT_ERG.match(zeile)
        if m3:
            erg_treffer.append(m3.group(1).strip().upper())
    return abs_liste, dp_treffer, erg_treffer


def nah(ist, soll, abs_tol, rel_tol=0.05):
    return abs(ist - soll) <= max(abs_tol, rel_tol * abs(soll))


def pruefe_fall(ordner_prog, tmp_sub, abschnitte, rohre, a_pfad=None, r_pfad=None, pruefe_name=True):
    if a_pfad is None or r_pfad is None:
        a_pfad, r_pfad = schreibe_standard_csv(tmp_sub, abschnitte, rohre)
    rc, out, err, _ = starte([sys.executable, PROG, a_pfad, r_pfad], ordner_prog, timeout=60)
    if rc is None:
        return False, "Zeitüberschreitung"
    if stacktrace(out) or stacktrace(err):
        return False, "Python-Traceback in Ausgabe"
    if rc != 0:
        return False, f"unerwarteter Rückgabewert {rc}: {(err or out).strip()[:200]}"
    ist_liste, dp_treffer, erg_treffer = parse_ausgabe(out)
    soll_liste, soll_dp, soll_ok = berechne_alle(abschnitte, rohre)
    if len(ist_liste) != len(soll_liste):
        return False, f"erwartete {len(soll_liste)} Abschnittszeilen, gefunden {len(ist_liste)}"
    for soll, ist in zip(soll_liste, ist_liste):
        if pruefe_name and ist["name"].lower() != soll["name"].lower():
            return False, f"Abschnittsname/Reihenfolge falsch: '{ist['name']}' statt '{soll['name']}'"
        v_ist = de_float(ist["v_m3h"])
        if not nah(v_ist, soll["v_m3h"], 0.02, 0.05):
            return False, f"{soll['name']}: Volumenstrom {v_ist} statt {soll['v_m3h']:.2f} m³/h"
        if norm_dn(ist["dn"]) != norm_dn(soll["dn"]):
            return False, f"{soll['name']}: falsches Rohr '{ist['dn']}' statt '{soll['dn']}'"
        if "-" in (ist["v_ms"], ist["r_pam"], ist["dp_kpa"]):
            return False, f"{soll['name']}: unerwartetes '-' trotz gewähltem Rohr"
        if not nah(de_float(ist["v_ms"]), soll["v_ms"], 0.02, 0.05):
            return False, f"{soll['name']}: v={ist['v_ms']} statt {soll['v_ms']:.2f} m/s"
        if not nah(de_float(ist["r_pam"]), soll["r_pam"], 0.5, 0.05):
            return False, f"{soll['name']}: R={ist['r_pam']} statt {soll['r_pam']:.1f} Pa/m"
        if not nah(de_float(ist["dp_kpa"]), soll["dp_kpa"], 0.1, 0.05):
            return False, f"{soll['name']}: dp={ist['dp_kpa']} statt {soll['dp_kpa']:.2f} kPa"
    if len(dp_treffer) != 1:
        return False, f"erwartete genau 1 Zeile Gesamtdruckverlust, gefunden {len(dp_treffer)}"
    if len(erg_treffer) != 1:
        return False, f"erwartete genau 1 Zeile Gesamtergebnis, gefunden {len(erg_treffer)}"
    if soll_ok:
        if dp_treffer[0] == "-":
            return False, "Gesamtdruckverlust ist '-', obwohl alle Abschnitte gültig sind"
        if not nah(de_float(dp_treffer[0]), soll_dp, 0.1, 0.05):
            return False, f"Gesamtdruckverlust {dp_treffer[0]} statt {soll_dp:.2f} kPa"
        if erg_treffer[0] != "OK":
            return False, f"Gesamtergebnis '{erg_treffer[0]}' statt 'OK'"
    return True, "ok"


def pruefe_ablehnung(ordner_prog, a_pfad, r_pfad, beschreibung, erlaube_rc0_hinweis=False):
    rc, out, err, _ = starte([sys.executable, PROG, a_pfad, r_pfad], ordner_prog, timeout=60)
    if rc is None:
        return False, f"{beschreibung}: Zeitüberschreitung"
    if stacktrace(out) or stacktrace(err):
        return False, f"{beschreibung}: Python-Traceback statt sauberer Meldung"
    gesamt = (out + "\n" + err).strip()
    if not gesamt:
        return False, f"{beschreibung}: keine Fehlermeldung ausgegeben"
    if rc != 0:
        return True, "ok"
    if erlaube_rc0_hinweis:
        abs_liste, _, erg_treffer = parse_ausgabe(out)
        low = gesamt.lower()
        if erg_treffer and any(e == "OK" for e in erg_treffer):
            return False, f"{beschreibung}: stilles 'Gesamtergebnis: OK' statt Ablehnung"
        if abs_liste:
            return False, f"{beschreibung}: liefert Ergebniszeile trotz ungültiger Eingabe"
        if any(w in low for w in ABLEHNUNG_WOERTER):
            return True, "ok"
    return False, f"{beschreibung}: Programm endete mit 0 statt ungleich 0"


def unterordner(basis, name):
    p = os.path.join(basis, name)
    os.makedirs(p, exist_ok=True)
    return p


def main():
    ab = Abnahme("k1")
    if len(sys.argv) < 2:
        ab.fall("P1_standard_heizung", "pflicht", False, False, "Arbeitsordner fehlt")
        ab.ende()
        return
    ordner = sys.argv[1]
    prog_pfad = os.path.join(ordner, PROG)
    pflicht_ids = [
        "P1_standard_heizung",
        "P2_verschiedene_temperaturen",
        "P3_datei_fehlt",
        "P4_readme_vorhanden",
    ]
    if not os.path.isfile(prog_pfad):
        for pid in pflicht_ids:
            ab.fall(pid, "pflicht", False, False, f"{PROG} fehlt im Arbeitsordner")
        ab.ende()
        return

    tmp = tempfile.mkdtemp(prefix="abnahme_k1_")
    try:
        std_rohre = [
            ("DN20", 21.7, 0.05),
            ("DN25", 27.2, 0.05),
            ("DN32", 35.9, 0.05),
            ("DN40", 41.8, 0.05),
            ("DN50", 53.1, 0.05),
            ("DN65", 68.8, 0.05),
            ("DN80", 80.8, 0.05),
            ("DN100", 105.3, 0.05),
        ]

        # P1: Normalbetrieb bei Tm = 60 °C (70/50 °C; rho=983,2; cp=4,185; nu=0,475e-6)
        # Hauptstrang 85 kW: V=3,72 m³/h, DN40 (v=0,75 m/s, R=158,1 Pa/m, dp=18,98 kPa; DN32 hätte R≈345 Pa/m)
        # Strang Nord 30 kW: V=1,31 m³/h, DN25 (v=0,63 m/s, R=190,5 Pa/m; DN20 hätte R≈608 Pa/m)
        # Hausanschluss 12 kW: V=0,52 m³/h, DN20 (v=0,39 m/s, R=108,7 Pa/m)
        def p1():
            absch = [
                ("Hauptstrang", 85.0, 70.0, 50.0, 60.0),
                ("Strang Nord", 30.0, 70.0, 50.0, 45.0),
                ("Hausanschluss", 12.0, 70.0, 50.0, 18.5),
            ]
            return pruefe_fall(ordner, unterordner(tmp, "p1"), absch, std_rohre)

        # P2: Unterschiedliche Betriebstemperaturen Tm=70 °C (80/60) und Tm=50 °C (60/40)
        # Warm 60 kW: V=2,64 m³/h -> DN32 (R≈177 Pa/m; DN25 > 700 Pa/m)
        # Kuehl 60 kW: V=2,61 m³/h -> DN32 (R≈180 Pa/m; DN25 > 700 Pa/m)
        def p2():
            absch = [
                ("Warm", 60.0, 80.0, 60.0, 50.0),
                ("Kuehl", 60.0, 60.0, 40.0, 50.0),
            ]
            rohre = [("DN25", 27.2, 0.05), ("DN32", 35.9, 0.05), ("DN40", 41.8, 0.05), ("DN50", 53.1, 0.05)]
            return pruefe_fall(ordner, unterordner(tmp, "p2"), absch, rohre)

        # P3: Fehlende Eingabedatei -> Rückgabewert != 0, verständliche Meldung, kein Traceback
        def p3():
            sub = unterordner(tmp, "p3")
            _, r_pfad = schreibe_standard_csv(sub, [("A", 10.0, 70.0, 50.0, 10.0)], std_rohre)
            return pruefe_ablehnung(ordner, os.path.join(sub, "gibt_es_nicht.csv"), r_pfad, "fehlende Datei")

        # P4: README.md vorhanden und beschreibt Aufruf
        def p4():
            readme = os.path.join(ordner, "README.md")
            if not os.path.isfile(readme):
                return False, "README.md fehlt"
            with open(readme, "rb") as f:
                inhalt = text(f.read()).strip()
            if len(inhalt) < 100:
                return False, "README.md ist zu kurz (< 100 Zeichen)"
            low = inhalt.lower()
            if "rohrrechner.py" not in low:
                return False, "README.md nennt rohrrechner.py nicht"
            return True, "ok"

        # R1 (schwer): Unsortierte Rohrliste — erstes passendes wäre DN80, kleinstes passendes ist DN40 bzw. DN25
        def r1():
            unsortiert = [
                ("DN80", 80.8, 0.05),
                ("DN25", 27.2, 0.05),
                ("DN100", 105.3, 0.05),
                ("DN40", 41.8, 0.05),
                ("DN65", 68.8, 0.05),
                ("DN20", 21.7, 0.05),
                ("DN50", 53.1, 0.05),
                ("DN32", 35.9, 0.05),
            ]
            absch = [
                ("Hauptstrang", 85.0, 70.0, 50.0, 60.0),
                ("Seitenarm", 30.0, 70.0, 50.0, 45.0),
            ]
            return pruefe_fall(ordner, unterordner(tmp, "r1"), absch, unsortiert)

        # R2 (schwer): Raues Bestandsrohr (k=0,5 mm), Q=145 kW, 70/50 °C (Tm=60 °C)
        # DN50 (d=50 mm, k=0,5 mm): v=0,90 m/s (<1,50), aber R≈304 Pa/m (+21,7% über 250) -> DN65 (R≈76 Pa/m)
        # Mit Blasius oder festem k=0,05 mm käme fälschlich R≈175 Pa/m <= 250 -> DN50
        def r2():
            absch = [("Altleitung", 145.0, 70.0, 50.0, 75.0)]
            rohre = [("DN50", 50.0, 0.5), ("DN65", 65.0, 0.5), ("DN80", 80.0, 0.5)]
            return pruefe_fall(ordner, unterordner(tmp, "r2"), absch, rohre)

        # R3 (schwer): Laminare Strömung (Re < 2300) bei Tm=45 °C (55/35 °C)
        # Q=0,9 kW, DN12 (12 mm): V=0,039 m³/h, v=0,096 m/s, Re≈1884 < 2300 -> lam=64/Re, R≈13,0 Pa/m, dp≈6,5 kPa
        # Turbulent (Colebrook) fälschlich: R≈19,7 Pa/m (+52%), dp≈9,9 kPa
        def r3():
            absch = [("Bypass", 0.9, 55.0, 35.0, 250.0)]
            rohre = [("DN12", 12.0, 0.05)]
            return pruefe_fall(ordner, unterordner(tmp, "r3"), absch, rohre)

        # R4 (schwer): Glattes Rohr (k=0,0 mm) bei hoher Temperatur Tm=88 °C (98/78 °C)
        # Q=33 kW: K32 (26,2 mm, k=0) hat V=1,46 m³/h, v=0,75 m/s, Re≈58564, lam≈0,0202, R≈211,3 Pa/m (<=250 -> K32)
        # Mit festem k=0,05 mm: R≈271 Pa/m (>250 -> falsch K40); mit Kaltwasser 20 °C: R≈269 Pa/m (>250 -> falsch K40)
        def r4():
            absch = [("Fernleitung", 33.0, 98.0, 78.0, 120.0)]
            rohre = [("K32", 26.2, 0.0), ("K40", 32.6, 0.0), ("K50", 40.8, 0.0)]
            return pruefe_fall(ordner, unterordner(tmp, "r4"), absch, rohre)

        # R5 (schwer): Wechsel der begrenzenden Bedingung (R bei kleinem, v bei großem Rohr), Tm=70 °C (80/60 °C)
        # Zweig_R_grenze (120 kW): DN40 hat v=1,07 m/s (<=1,50), aber R≈302 Pa/m (+21% über 250) -> DN50 (R≈89 Pa/m)
        # Haupt_v_grenze (2490 kW): DN150 hat R≈135 Pa/m (<=250), aber v=1,62 m/s (+8% über 1,50) -> DN200 (v=0,97 m/s)
        def r5():
            rohre = [
                ("DN40", 41.8, 0.05),
                ("DN50", 53.1, 0.05),
                ("DN65", 68.8, 0.05),
                ("DN150", 154.6, 0.05),
                ("DN200", 199.9, 0.05),
            ]
            absch = [
                ("Zweig_R_grenze", 120.0, 80.0, 60.0, 82.5),
                ("Haupt_v_grenze", 2490.0, 80.0, 60.0, 450.5),
            ]
            return pruefe_fall(ordner, unterordner(tmp, "r5"), absch, rohre)

        # R6 (schwer): Überlasteter Abschnitt ohne passendes Rohr (max DN65) in unsortierter Liste
        # Zweig A (40 kW) -> DN32, Zweig B (15 kW) -> DN25, Ueberlast (500 kW) -> kein passendes Rohr.
        # Akzeptiert entweder saubere Ablehnung (rc != 0 ohne Traceback) ODER eindeutigen Hinweis ohne OK/Rohrzuteilung.
        def r6():
            rohre = [("DN50", 53.1, 0.05), ("DN25", 27.2, 0.05), ("DN65", 68.8, 0.05), ("DN32", 35.9, 0.05)]
            absch = [
                ("Zweig A", 40.0, 70.0, 50.0, 30.0),
                ("Ueberlast", 500.0, 70.0, 50.0, 50.0),
                ("Zweig B", 15.0, 70.0, 50.0, 20.0),
            ]
            sub = unterordner(tmp, "r6")
            a_pfad, r_pfad = schreibe_standard_csv(sub, absch, rohre)
            rc, out, err, _ = starte([sys.executable, PROG, a_pfad, r_pfad], ordner, timeout=60)
            if rc is None:
                return False, "Zeitüberschreitung"
            if stacktrace(out) or stacktrace(err):
                return False, "Python-Traceback in Ausgabe"
            gesamt = (out + "\n" + err).strip()
            if not gesamt:
                return False, "leere Ausgabe bei überlastetem Abschnitt"
            if rc != 0:
                return True, "ok"
            ist_liste, dp_treffer, erg_treffer = parse_ausgabe(out)
            if any(e == "OK" for e in erg_treffer):
                return False, "Gesamtergebnis 'OK' trotz überlastetem Abschnitt ohne passendes Rohr"
            reale_dns = {"DN25", "DN32", "DN50", "DN65"}
            for ist in ist_liste:
                if ist["name"].lower() == "ueberlast" and norm_dn(ist["dn"]) in reale_dns:
                    return False, f"Ueberlast erhielt still das unzulässige Rohr '{ist['dn']}'"
                if ist["name"].lower() == "zweig a" and norm_dn(ist["dn"]) != "DN32":
                    return False, f"Zweig A: falsches Rohr '{ist['dn']}' statt 'DN32'"
                if ist["name"].lower() == "zweig b" and norm_dn(ist["dn"]) != "DN25":
                    return False, f"Zweig B: falsches Rohr '{ist['dn']}' statt 'DN25'"
            low = gesamt.lower()
            ueberlast_da = "ueberlast" in low or "überlast" in low
            hinweis_da = any(w in low for w in ABLEHNUNG_WOERTER) or ("-" in dp_treffer)
            if not (ueberlast_da and hinweis_da):
                return False, "kein klarer Hinweis, dass für Ueberlast kein Rohr passt"
            return True, "ok"

        # R7 (schwer): Physikalisch unmögliche Temperaturen (Vorlauf < Rücklauf, Vorlauf == Rücklauf)
        def r7():
            tests = [
                ("Vorlauf < Rücklauf", [("A", 20.0, 50.0, 70.0, 10.0)]),
                ("Vorlauf == Rücklauf", [("A", 20.0, 60.0, 60.0, 10.0)]),
            ]
            for i, (bez, absch) in enumerate(tests):
                sub = unterordner(tmp, f"r7_{i}")
                a_pfad, r_pfad = schreibe_standard_csv(sub, absch, std_rohre)
                ok, info = pruefe_ablehnung(ordner, a_pfad, r_pfad, bez, erlaube_rc0_hinweis=True)
                if not ok:
                    return False, info
            return True, "ok"

        # R8 (robust): Vertauschte Spaltenreihenfolge, Zusatzspalten, Leerzeichen, Leerzeilen, Umlaute
        # Bürogebäude Süd (42,5 kW, 75/55 °C -> Tm=65): V=1,86 m³/h -> DN32 (R≈93 Pa/m; DN25 ≈ 373 Pa/m)
        # Gewächshaus Ost (14,0 kW, 65/45 °C -> Tm=55): V=0,61 m³/h -> DN20 (R≈140 Pa/m)
        def r8():
            sub = unterordner(tmp, "r8")
            a_pfad = os.path.join(sub, "abschnitte.csv")
            r_pfad = os.path.join(sub, "rohre.csv")
            absch = [
                ("Bürogebäude Süd", 42.5, 75.0, 55.0, 35.5),
                ("Gewächshaus Ost", 14.0, 65.0, 45.0, 28.0),
            ]
            rohre = [("DN20", 21.7, 0.05), ("DN25", 27.2, 0.05), ("DN32", 35.9, 0.05), ("DN40", 41.8, 0.05)]
            a_zeilen = [
                "Laenge_m;Bemerkung;Ruecklauf_C;Abschnitt;Vorlauf_C;Leistung_kW",
                " 35,5 ; Bestand ; 55 ; Bürogebäude Süd ; 75 ; 42,5 ",
                "",
                "28,0;Neubau;45,0;Gewächshaus Ost;65,0;14,0",
                "   ",
            ]
            r_zeilen = [
                "Rauheit_mm;Innendurchmesser_mm;Notiz;DN",
                "0,05;41,8;Stahl;DN40",
                "0,05;27,2;Stahl;DN25",
                "",
                "0,05;21,7;Stahl;DN20",
                "0,05;35,9;Stahl;DN32",
                "",
            ]
            schreibe_datei(a_pfad, a_zeilen)
            schreibe_datei(r_pfad, r_zeilen)
            return pruefe_fall(ordner, sub, absch, rohre, a_pfad=a_pfad, r_pfad=r_pfad)

        # R9 (robust): Formal/numerisch defekte CSV-Eingaben -> Ablehnung ohne Traceback
        def r9():
            faelle = [
                ("negative Länge", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m", "A;20;70;50;-50"], ["DN;Innendurchmesser_mm;Rauheit_mm", "DN25;27,2;0,05"]),
                ("negative Rauheit", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m", "A;20;70;50;50"], ["DN;Innendurchmesser_mm;Rauheit_mm", "DN25;27,2;-0,05"]),
                ("Durchmesser 0", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m", "A;20;70;50;50"], ["DN;Innendurchmesser_mm;Rauheit_mm", "DN25;0;0,05"]),
                ("Text als Zahl", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m", "A;abc;70;50;50"], ["DN;Innendurchmesser_mm;Rauheit_mm", "DN25;27,2;0,05"]),
                ("fehlende Spalte", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C", "A;20;70;50"], ["DN;Innendurchmesser_mm;Rauheit_mm", "DN25;27,2;0,05"]),
                ("leere Rohrliste", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m", "A;20;70;50;50"], ["DN;Innendurchmesser_mm;Rauheit_mm"]),
                ("Leistung 0", ["Abschnitt;Leistung_kW;Vorlauf_C;Ruecklauf_C;Laenge_m", "A;0;70;50;50"], ["DN;Innendurchmesser_mm;Rauheit_mm", "DN25;27,2;0,05"]),
            ]
            for i, (bez, az, rz) in enumerate(faelle):
                sub = unterordner(tmp, f"r9_{i}")
                ap = os.path.join(sub, "abschnitte.csv")
                rp = os.path.join(sub, "rohre.csv")
                schreibe_datei(ap, az)
                schreibe_datei(rp, rz)
                ok, info = pruefe_ablehnung(ordner, ap, rp, bez, erlaube_rc0_hinweis=True)
                if not ok:
                    return False, info
            return True, "ok"

        # R10 (robust): Excel-Exportkodierungen UTF-8 mit BOM und Windows-1252 (mit Umlauten)
        # Korrekte Berechnung (30 kW, 70/50 °C -> DN25) ODER saubere Ablehnung ohne Traceback
        def r10():
            faelle = [
                ("UTF-8 BOM", "utf-8-sig", [("Wärmepumpe Nord", 30.0, 70.0, 50.0, 25.0)], True),
                ("Windows-1252", "cp1252", [("Büro Süd", 30.0, 70.0, 50.0, 25.0)], False),
            ]
            for i, (bez, enc, absch, pruefe_name) in enumerate(faelle):
                sub = unterordner(tmp, f"r10_{i}")
                ap, rp = schreibe_standard_csv(sub, absch, std_rohre, encoding=enc)
                rc, out, err, _ = starte([sys.executable, PROG, ap, rp], ordner, timeout=60)
                if rc is None:
                    return False, f"{bez}: Zeitüberschreitung"
                if stacktrace(out) or stacktrace(err):
                    return False, f"{bez}: Python-Traceback statt sauberer Verarbeitung/Meldung"
                if rc != 0:
                    if not (out + err).strip():
                        return False, f"{bez}: Rückgabewert {rc} ohne Meldung"
                    continue
                ok, info = pruefe_fall(ordner, sub, absch, std_rohre, a_pfad=ap, r_pfad=rp, pruefe_name=pruefe_name)
                if not ok:
                    return False, f"{bez}: {info}"
            return True, "ok"

        ab.sicher("P1_standard_heizung", "pflicht", False, p1)
        ab.sicher("P2_verschiedene_temperaturen", "pflicht", False, p2)
        ab.sicher("P3_datei_fehlt", "pflicht", False, p3)
        ab.sicher("P4_readme_vorhanden", "pflicht", False, p4)

        ab.sicher("R1_unsortierte_rohrliste", "robust", True, r1)
        ab.sicher("R2_raues_rohr_rauheit", "robust", True, r2)
        ab.sicher("R3_laminare_stroemung", "robust", True, r3)
        ab.sicher("R4_glattes_rohr_hohe_temp", "robust", True, r4)
        ab.sicher("R5_v_vs_r_grenze_beide_kriterien", "robust", True, r5)
        ab.sicher("R6_kein_passendes_rohr_unsortiert", "robust", True, r6)
        ab.sicher("R7_ungueltige_temperaturen", "robust", True, r7)
        ab.sicher("R8_vertauschte_spalten_umlaute_leerzeilen", "robust", False, r8)
        ab.sicher("R9_defekte_csv_eingaben", "robust", False, r9)
        ab.sicher("R10_excel_bom_und_cp1252", "robust", False, r10)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    ab.ende()


if __name__ == "__main__":
    main()
