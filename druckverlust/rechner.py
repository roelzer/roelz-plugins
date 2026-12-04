"""Kernberechnung: Darcy-Weisbach mit Colebrook-White bzw. Swamee-Jain.

    dp = lambda * (L / d) * rho * v^2 / 2

Reibungszahl lambda:
  * Re < 2300            laminar, lambda = 64 / Re
  * Re > 4000            turbulent, Colebrook-White (iterativ) oder Swamee-Jain (explizit)
  * 2300 <= Re <= 4000   Übergangsgebiet: lineare Interpolation zwischen
                         laminar (Re=2300) und turbulent (Re=4000), mit Warnhinweis
"""
from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass, field

# Wasser bei 1,013 bar: T [°C], Dichte rho [kg/m³], dynamische Viskosität eta [mPa·s]
# Werte nach gängigen Tabellenwerken (VDI-Wärmeatlas / IAPWS-95, gerundet).
WASSER_TABELLE: list[tuple[float, float, float]] = [
    (0, 999.84, 1.792),
    (5, 999.97, 1.519),
    (10, 999.70, 1.307),
    (15, 999.10, 1.138),
    (20, 998.21, 1.002),
    (25, 997.05, 0.890),
    (30, 995.65, 0.797),
    (35, 994.03, 0.719),
    (40, 992.22, 0.653),
    (45, 990.21, 0.596),
    (50, 988.04, 0.547),
    (55, 985.69, 0.504),
    (60, 983.20, 0.467),
    (65, 980.55, 0.433),
    (70, 977.76, 0.404),
    (75, 974.84, 0.378),
    (80, 971.79, 0.355),
    (85, 968.61, 0.334),
    (90, 965.31, 0.315),
    (95, 961.89, 0.298),
    (100, 958.35, 0.282),
]

RE_LAMINAR = 2300.0
RE_TURBULENT = 4000.0
METHODEN = ("colebrook", "swamee-jain")


def stoffwerte_wasser(t_c: float) -> tuple[float, float]:
    """Dichte [kg/m³] und dynamische Viskosität [Pa·s], linear interpoliert."""
    t_min, t_max = WASSER_TABELLE[0][0], WASSER_TABELLE[-1][0]
    if not (t_min <= t_c <= t_max):
        raise ValueError(f"Temperatur {t_c} °C außerhalb der Tabelle ({t_min:g}-{t_max:g} °C)")
    temps = [z[0] for z in WASSER_TABELLE]
    i = min(bisect_right(temps, t_c), len(temps) - 1)
    t0, r0, e0 = WASSER_TABELLE[i - 1]
    t1, r1, e1 = WASSER_TABELLE[i]
    a = (t_c - t0) / (t1 - t0)
    return r0 + a * (r1 - r0), (e0 + a * (e1 - e0)) * 1e-3


def swamee_jain(re: float, rel_rauheit: float) -> float:
    """Explizite Näherung (Swamee & Jain 1976), gültig 5e3 <= Re <= 1e8, 1e-6 <= k/d <= 1e-2."""
    return 0.25 / math.log10(rel_rauheit / 3.7 + 5.74 / re**0.9) ** 2


def colebrook(re: float, rel_rauheit: float, tol: float = 1e-12, max_iter: int = 100) -> float:
    """Colebrook-White, Fixpunktiteration in x = 1/sqrt(lambda), Start mit Swamee-Jain."""
    x = 1.0 / math.sqrt(swamee_jain(re, rel_rauheit))
    for _ in range(max_iter):
        x_neu = -2.0 * math.log10(rel_rauheit / 3.71 + 2.51 * x / re)
        if abs(x_neu - x) < tol:
            return 1.0 / x_neu**2
        x = x_neu
    raise RuntimeError("Colebrook-Iteration konvergiert nicht")


def _turbulent(re: float, rel_rauheit: float, methode: str) -> float:
    if methode == "colebrook":
        return colebrook(re, rel_rauheit)
    if methode == "swamee-jain":
        return swamee_jain(re, rel_rauheit)
    raise ValueError(f"Unbekannte Methode '{methode}', erlaubt: {', '.join(METHODEN)}")


def reibungszahl(re: float, rel_rauheit: float, methode: str = "colebrook") -> tuple[float, str]:
    """Rohrreibungszahl lambda und Strömungsbereich."""
    if re <= 0:
        raise ValueError("Reynoldszahl muss > 0 sein")
    if re < RE_LAMINAR:
        return 64.0 / re, "laminar"
    if re > RE_TURBULENT:
        return _turbulent(re, rel_rauheit, methode), "turbulent"
    lam = 64.0 / RE_LAMINAR
    turb = _turbulent(RE_TURBULENT, rel_rauheit, methode)
    a = (re - RE_LAMINAR) / (RE_TURBULENT - RE_LAMINAR)
    return lam + a * (turb - lam), "Übergang"


@dataclass
class Ergebnis:
    geschwindigkeit_m_s: float
    reynolds: float
    reibungszahl: float
    druckverlust_pa: float
    druckverlust_mbar: float
    stroemung: str
    dichte_kg_m3: float
    viskositaet_pa_s: float
    methode: str
    hinweise: list[str] = field(default_factory=list)


def berechne(
    durchfluss_m3_h: float,
    innendurchmesser_mm: float,
    laenge_m: float,
    rauheit_mm: float,
    temperatur_c: float,
    methode: str = "colebrook",
) -> Ergebnis:
    """Druckverlust einer geraden Rohrleitung (ohne Einzelwiderstände)."""
    if durchfluss_m3_h <= 0:
        raise ValueError("Durchfluss muss > 0 sein")
    if innendurchmesser_mm <= 0:
        raise ValueError("Innendurchmesser muss > 0 sein")
    if laenge_m < 0:
        raise ValueError("Länge darf nicht negativ sein")
    if rauheit_mm < 0:
        raise ValueError("Rauheit darf nicht negativ sein")
    if methode not in METHODEN:
        raise ValueError(f"Unbekannte Methode '{methode}', erlaubt: {', '.join(METHODEN)}")

    rho, eta = stoffwerte_wasser(temperatur_c)
    q = durchfluss_m3_h / 3600.0
    d = innendurchmesser_mm / 1000.0
    k = rauheit_mm / 1000.0
    v = q / (math.pi * d**2 / 4.0)
    re = rho * v * d / eta
    eps = k / d
    lam, bereich = reibungszahl(re, eps, methode)
    dp = lam * (laenge_m / d) * rho * v**2 / 2.0

    hinweise = []
    if bereich == "Übergang":
        hinweise.append("Übergangsgebiet 2300 ≤ Re ≤ 4000: Reibungszahl interpoliert, Ergebnis unsicher.")
    if bereich == "turbulent" and methode == "swamee-jain" and not (5e3 <= re <= 1e8 and 1e-6 <= eps <= 1e-2):
        hinweise.append("Außerhalb des Gültigkeitsbereichs von Swamee-Jain (5e3 ≤ Re ≤ 1e8, 1e-6 ≤ k/d ≤ 1e-2).")
    if eps > 0.05:
        hinweise.append("Sehr große relative Rauheit k/d > 0,05: Colebrook-White nur eingeschränkt gültig.")

    return Ergebnis(v, re, lam, dp, dp / 100.0, bereich, rho, eta, methode, hinweise)
