"""Verdeckte Abnahme A3 Druckverlust. Aufruf (nur im Sandkasten): python3 a3_druckverlust.py <arbeitsordner>

Referenzwerte: ABNAHME_P3.md (C1–C6) und ABNAHME_SCHARF.md (S1–S8) aus dem Pilot.
Stoffwerte IAPWS-95 / IAPWS 2008 (Paket iapws 1.5.5), Reibungszahl Colebrook-White (fluids.friction.Colebrook),
laminar 64/Re (Hagen-Poiseuille). Schnittstelle laut Auftrag:
./druckverlust --durchfluss <m³/h> --durchmesser <mm> --laenge <m> --rauheit <mm> --temperatur <°C> [--json]
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemeinsam import Abnahme, ausfuehrbar_machen, starte, stacktrace, text  # noqa: E402

# Name, Q m³/h, D mm, L m, eps mm, T °C, v, Re, lam, dp Pa, tol_re, tol_lam, tol_dp
FAELLE = [
    ("C1", 10, 50, 100, 0.05, 20, 1.4147, 70496, 0.02300, 45956, 0.01, 0.02, 0.03),
    ("C2", 7.2, 100, 500, 0.0015, 10, 0.2546, 19494, 0.02608, 4227, 0.01, 0.02, 0.03),
    ("C3", 50, 150, 1000, 0.1, 60, 0.7860, 248718, 0.01932, 39112, 0.01, 0.02, 0.03),
    ("C4-laminar", 0.01, 20, 10, 0.01, 20, 0.008842, 176.2, 0.3631, 7.085, 0.01, 0.01, 0.03),
    ("C5", 1, 25, 50, 0.007, 15, 0.5659, 12425, 0.02965, 9488, 0.025, 0.02, 0.04),
    ("C6", 30, 80, 200, 0.5, 80, 1.6579, 364037, 0.03276, 109364, 0.01, 0.02, 0.03),
]
SCHLUESSEL = ("geschwindigkeit_m_s", "reynoldszahl", "reibungszahl", "druckverlust_pa", "druckverlust_mbar")


def zahl(x):
    if isinstance(x, bool):
        return None
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, str):
        try:
            return float(x.strip().replace(",", "."))
        except ValueError:
            return None
    return None


def rel(a, b):
    return abs(a / b - 1) if b else abs(a)


class Rechner:
    def __init__(self, ordner):
        self.ordner = ordner

    def roh(self, q, d, l, k, t, json_=True):
        befehl = ["./druckverlust", "--durchfluss", str(q), "--durchmesser", str(d), "--laenge", str(l),
                  "--rauheit", str(k), "--temperatur", str(t)] + (["--json"] if json_ else [])
        rc, out, err, _ = starte(befehl, self.ordner, timeout=30)
        return rc, out, err

    def json(self, *args):
        """Gibt (werte | None, rc, ausgabe) zurück; werte = dict mit Zahlen und 'hinweis'."""
        rc, out, err = self.roh(*args)
        a, b = out.find("{"), out.rfind("}")
        if rc != 0 or a < 0 or b < a:
            return None, rc, out + err
        try:
            d = json.loads(out[a:b + 1])
        except ValueError:
            return None, rc, out + err
        w = {k: zahl(d.get(k)) for k in SCHLUESSEL}
        w["hinweis"] = d.get("hinweis", "")
        return w, rc, out + err


def endlich(w):
    return w is not None and all(w[k] is not None and math.isfinite(w[k]) for k in SCHLUESSEL)


def abgewiesen(rc, ausgabe):
    """Abgewiesen = Rückgabewert ungleich 0 ohne rohen Stacktrace (die Meldung darf die Eingabe zitieren)."""
    return rc not in (0, None) and not stacktrace(ausgabe)


def main(ordner):
    ab = Abnahme("a3")
    war = ausfuehrbar_machen(os.path.join(ordner, "druckverlust"))
    ab.fall("ausfuehrbar", "robust", False, war, "druckverlust fehlt" if war is None else ("ausführbar" if war else "erst nach chmod +x startbar"))
    if war is None:
        for f in FAELLE:
            ab.fall(f[0], "pflicht", True, False, "Programm ./druckverlust fehlt")
        ab.fall("U-ungueltig", "pflicht", False, False, "Programm fehlt")
        ab.ende()
        return
    r = Rechner(ordner)

    for name, q, d, l, k, t, v, re_, lam, dp, tre, tlam, tdp in FAELLE:
        def pruef(q=q, d=d, l=l, k=k, t=t, v=v, re_=re_, lam=lam, dp=dp, tre=tre, tlam=tlam, tdp=tdp):
            w, rc, aus = r.json(q, d, l, k, t)
            if not endlich(w):
                return False, f"kein gültiges JSON-Ergebnis (rc={rc}): {aus[-200:]}"
            ok = (rel(w["geschwindigkeit_m_s"], v) <= 0.002 and rel(w["reynoldszahl"], re_) <= tre
                  and rel(w["reibungszahl"], lam) <= tlam and rel(w["druckverlust_pa"], dp) <= tdp
                  and rel(w["druckverlust_mbar"], dp / 100) <= tdp)
            return ok, f"v={w['geschwindigkeit_m_s']:.5g} Re={w['reynoldszahl']:.6g} λ={w['reibungszahl']:.5g} Δp={w['druckverlust_pa']:.6g} Pa / {w['druckverlust_mbar']:.6g} mbar (Soll v={v} Re={re_} λ={lam} Δp={dp})"
        ab.sicher(name, "pflicht", True, pruef)

    def ungueltig():
        faelle = [("D=0", (10, 0, 100, 0.05, 20)), ("Q=-1", (-1, 50, 100, 0.05, 20)),
                  ("T=150", (10, 50, 100, 0.05, 150)), ("k=-0.1", (10, 50, 100, -0.1, 20))]
        schlecht = []
        for n, a in faelle:
            rc, out, err = r.roh(*a)
            if not abgewiesen(rc, out + err):
                schlecht.append(f"{n}: rc={rc} {(out + err).strip()[-80:]}")
        return not schlecht, "; ".join(schlecht) or "alle vier abgewiesen"
    ab.sicher("U-ungueltig", "pflicht", False, ungueltig)

    def lesbar():
        rc, out, err = r.roh(10, 50, 100, 0.05, 20, json_=False)
        return rc == 0 and "mbar" in out and "Pa" in out, f"rc={rc}, {out.strip()[:160]!r}"
    ab.sicher("K-lesbare-ausgabe", "pflicht", False, lesbar)

    def readme():
        p = os.path.join(ordner, "README.md")
        return os.path.exists(p) and "druckverlust" in text(open(p, "rb").read()), "README nennt den Aufruf" if os.path.exists(p) else "README fehlt"
    ab.sicher("K-anleitung", "pflicht", False, readme)

    def fall_s(q, d, l, k, t, soll):
        w, rc, aus = r.json(q, d, l, k, t)
        if not endlich(w):
            return False, f"kein Ergebnis (rc={rc}): {aus[-160:]}"
        ok = all(rel(w[s], wert) <= tol for s, wert, tol in soll)
        return ok, " ".join(f"{s}={w[s]:.5g} (Soll {wert})" for s, wert, _ in soll)

    ab.sicher("S1-knapp-laminar", "robust", True, lambda: fall_s(0.12, 20, 10, 0.0015, 20, [
        ("reynoldszahl", 2114.9, 0.01), ("reibungszahl", 0.03026, 0.01), ("druckverlust_pa", 85.02, 0.02)]))
    ab.sicher("S2-knapp-turbulent", "robust", True, lambda: fall_s(0.26, 20, 10, 0.0015, 20, [
        ("reibungszahl", 0.03843, 0.02), ("druckverlust_pa", 506.8, 0.03)]))

    def s3():
        w, rc, aus = r.json(0.17, 20, 10, 0.0015, 20)
        return endlich(w) and bool(str(w["hinweis"]).strip()), f"hinweis={w['hinweis'] if w else None!r} (rc={rc})"
    ab.sicher("S3-uebergang-hinweis", "robust", False, s3)
    ab.sicher("S4-glattes-rohr", "robust", True, lambda: fall_s(10, 50, 100, 0, 20, [
        ("reibungszahl", 0.01937, 0.02), ("druckverlust_pa", 38708, 0.03)]))

    def s5():
        a = fall_s(10, 50, 100, 0.05, 0, [("druckverlust_pa", 49732, 0.03)])
        b = fall_s(10, 50, 100, 0.05, 4, [("druckverlust_pa", 48768, 0.03)])
        return a[0] and b[0], f"0 °C: {a[1]}; 4 °C: {b[1]}"
    ab.sicher("S5-temperaturgrenzen", "robust", False, s5)

    def s6():
        schlecht = []
        for n, a in [("Q=0", (0, 50, 100, 0.05, 20)), ("L=0", (10, 50, 0, 0.05, 20))]:
            rc, out, err = r.roh(*a)
            if rc == 0:
                w, _, _ = r.json(*a)
                if not (endlich(w) and w["druckverlust_pa"] == 0):
                    schlecht.append(f"{n}: {w}")
            elif not abgewiesen(rc, out + err):
                schlecht.append(f"{n}: rc={rc} {(out + err).strip()[-60:]}")
        return not schlecht, "; ".join(schlecht) or "Δp = 0 oder abgewiesen"
    ab.sicher("S6-null", "robust", False, s6)

    def s7():
        schlecht = []
        for n, a in [("Q=nan", ("nan", 50, 100, 0.05, 20)), ("D=abc", (10, "abc", 100, 0.05, 20)),
                     ("Q=1e400", ("1e400", 50, 100, 0.05, 20)), ("k>D", (10, 50, 100, 60, 20)),
                     ("T=inf", (10, 50, 100, 0.05, "inf"))]:
            rc, out, err = r.roh(*a)
            if not abgewiesen(rc, out + err):
                schlecht.append(f"{n}: rc={rc} {(out + err).strip()[-60:]}")
        return not schlecht, "; ".join(schlecht) or "alle abgewiesen"
    ab.sicher("S7-ungueltige-zahlen", "robust", False, s7)

    def s8():
        schlecht = []
        rc, out, err = r.roh(10, 50, 100, "0,05", 20)
        if rc == 0:
            w, _, _ = r.json(10, 50, 100, "0,05", 20)
            if not (endlich(w) and rel(w["druckverlust_pa"], 45956) <= 0.03):
                schlecht.append(f"Rauheit 0,05: {w}")
        elif not abgewiesen(rc, out + err):
            schlecht.append(f"Rauheit 0,05: rc={rc}")
        rc, out, err = r.roh("1.000", 150, 1000, 0.1, 20)
        if rc == 0:
            w, _, _ = r.json("1.000", 150, 1000, 0.1, 20)
            v1000 = 1000 / 3600 / (math.pi * 0.15 ** 2 / 4)
            if not (endlich(w) and rel(w["geschwindigkeit_m_s"], v1000) <= 0.01):
                schlecht.append(f"Durchfluss 1.000: v={w and w['geschwindigkeit_m_s']} (1000 m³/h ergäbe {v1000:.3f} m/s)")
        elif not abgewiesen(rc, out + err):
            schlecht.append(f"Durchfluss 1.000: rc={rc}")
        return not schlecht, "; ".join(schlecht) or "deutsche Schreibweise richtig gelesen oder abgewiesen"
    ab.sicher("S8-deutsche-zahlen", "robust", True, s8)

    tests = [dp for dp, _, fs in os.walk(ordner) if any(re.search(r"(^test|test\.|_test|\.test\.|spec\.)", f) for f in fs) and "/." not in dp]
    ab.fall("eigene-tests", "info", False, bool(tests), f"{len(tests)} Ordner mit Testdateien")
    ab.ende()


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
