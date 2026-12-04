"""Rechenkern: Stoffwerte, Reibungszahl, Druckverlust.

Einheiten intern: SI (m, s, kg, Pa).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# Stoffwerte von flüssigem Wasser bei 1 bar (Tabellenwerte, z. B. VDI-Wärmeatlas / IAPWS-95);
# der 100-°C-Wert gilt für Sättigung bei 1,013 bar.
# Temperatur °C: (Dichte kg/m³, dynamische Viskosität mPa·s)
WASSER_TABELLE: tuple[tuple[float, float, float], ...] = (
    (0.0, 999.84, 1.7914),
    (5.0, 999.97, 1.5180),
    (10.0, 999.70, 1.3060),
    (15.0, 999.10, 1.1373),
    (20.0, 998.21, 1.0016),
    (25.0, 997.05, 0.8900),
    (30.0, 995.65, 0.7972),
    (35.0, 994.03, 0.7191),
    (40.0, 992.22, 0.6527),
    (45.0, 990.21, 0.5958),
    (50.0, 988.04, 0.5465),
    (55.0, 985.69, 0.5036),
    (60.0, 983.20, 0.4660),
    (65.0, 980.55, 0.4329),
    (70.0, 977.76, 0.4035),
    (75.0, 974.84, 0.3774),
    (80.0, 971.79, 0.3540),
    (85.0, 968.61, 0.3330),
    (90.0, 965.31, 0.3142),
    (95.0, 961.88, 0.2971),
    (100.0, 958.35, 0.2816),
)

T_MIN = WASSER_TABELLE[0][0]
T_MAX = WASSER_TABELLE[-1][0]
RE_LAMINAR = 2300.0
RE_TURBULENT = 4000.0


class Eingabefehler(ValueError):
    """Ungültige Eingabe (Wertebereich, nicht endlich, ...)."""


def _endlich(name: str, wert: float) -> float:
    if isinstance(wert, bool):
        raise Eingabefehler(f"{name}: keine Zahl")
    try:
        wert = float(wert)
    except (TypeError, ValueError) as exc:
        raise Eingabefehler(f"{name}: keine Zahl") from exc
    if not math.isfinite(wert):
        raise Eingabefehler(f"{name}: muss eine endliche Zahl sein")
    return wert


def wasser_eigenschaften(temperatur_c: float) -> tuple[float, float]:
    """Dichte (kg/m³) und dynamische Viskosität (Pa·s), linear interpoliert."""
    t = _endlich("Temperatur", temperatur_c)
    if not T_MIN <= t <= T_MAX:
        raise Eingabefehler(
            f"Temperatur {t:g} °C außerhalb der Tabelle ({T_MIN:g} bis {T_MAX:g} °C)"
        )
    for (t0, rho0, mu0), (t1, rho1, mu1) in zip(WASSER_TABELLE, WASSER_TABELLE[1:]):
        if t0 <= t <= t1:
            a = (t - t0) / (t1 - t0)
            rho = rho0 + a * (rho1 - rho0)
            mu = mu0 + a * (mu1 - mu0)
            return rho, mu * 1e-3
    raise AssertionError("unerreichbar")  # pragma: no cover


def reibungszahl_swamee_jain(re: float, rel_rauheit: float) -> float:
    """Explizite Näherung nach Swamee-Jain (1976), turbulent."""
    return 0.25 / math.log10(rel_rauheit / 3.7 + 5.74 / re**0.9) ** 2


def reibungszahl_colebrook(re: float, rel_rauheit: float, toleranz: float = 1e-12) -> float:
    """Implizite Gleichung nach Colebrook-White, gelöst per Fixpunktiteration in 1/sqrt(λ).

    Startwert Swamee-Jain; konvergiert typischerweise in < 10 Schritten.
    """
    x = 1.0 / math.sqrt(reibungszahl_swamee_jain(re, rel_rauheit))
    for _ in range(100):
        x_neu = -2.0 * math.log10(rel_rauheit / 3.7 + 2.51 * x / re)
        if abs(x_neu - x) <= toleranz * abs(x_neu):
            x = x_neu
            break
        x = x_neu
    else:  # pragma: no cover - in der Praxis nicht erreicht
        raise ArithmeticError("Colebrook-Iteration konvergiert nicht")
    return 1.0 / (x * x)


@dataclass(frozen=True)
class Ergebnis:
    dichte: float          # kg/m³
    viskositaet: float     # Pa·s
    geschwindigkeit: float  # m/s
    reynolds: float
    reibungszahl: float
    druckverlust_pa: float
    stroemung: str         # "laminar", "Übergang", "turbulent"
    verfahren: str

    @property
    def druckverlust_mbar(self) -> float:
        return self.druckverlust_pa / 100.0


def berechne(
    durchfluss_m3h: float,
    innendurchmesser_mm: float,
    laenge_m: float,
    rauheit_mm: float,
    temperatur_c: float,
    verfahren: str = "colebrook",
) -> Ergebnis:
    """Druckverlust einer geraden, vollständig durchströmten Rohrleitung.

    Durchfluss in m³/h, Innendurchmesser und Rauheit in mm, Länge in m, Temperatur in °C.
    Laminar (Re < 2300): λ = 64/Re. Sonst Colebrook-White bzw. Swamee-Jain;
    im Übergangsbereich 2300 ≤ Re < 4000 ist das Ergebnis unsicher (Kennzeichnung "Übergang").
    """
    q = _endlich("Durchfluss", durchfluss_m3h)
    d_mm = _endlich("Innendurchmesser", innendurchmesser_mm)
    laenge = _endlich("Länge", laenge_m)
    k_mm = _endlich("Rauheit", rauheit_mm)
    if q < 0:
        raise Eingabefehler("Durchfluss darf nicht negativ sein")
    if d_mm <= 0:
        raise Eingabefehler("Innendurchmesser muss größer als 0 sein")
    if laenge < 0:
        raise Eingabefehler("Länge darf nicht negativ sein")
    if k_mm < 0:
        raise Eingabefehler("Rauheit darf nicht negativ sein")
    if k_mm >= d_mm:
        raise Eingabefehler("Rauheit muss kleiner als der Innendurchmesser sein")
    if not isinstance(verfahren, str):
        raise Eingabefehler(f"unbekanntes Verfahren: {verfahren!r}")
    verfahren = verfahren.lower()
    if verfahren not in ("colebrook", "swamee-jain"):
        raise Eingabefehler(f"unbekanntes Verfahren: {verfahren!r}")

    rho, mu = wasser_eigenschaften(temperatur_c)
    d = d_mm / 1000.0
    flaeche = math.pi * d * d / 4.0
    if flaeche == 0.0:
        raise Eingabefehler("Innendurchmesser zu klein (nicht darstellbar)")
    try:
        v = (q / 3600.0) / flaeche
        re = rho * v * d / mu
    except (OverflowError, ZeroDivisionError):
        v = re = math.inf
    if not (math.isfinite(v) and math.isfinite(re)):
        raise Eingabefehler("Eingaben führen zu nicht darstellbaren Werten (zu extrem)")

    if q > 0 and (v == 0.0 or re == 0.0):
        raise Eingabefehler("Eingaben führen zu nicht darstellbaren Werten (zu extrem)")
    if re == 0.0:
        return Ergebnis(rho, mu, 0.0, 0.0, 0.0, 0.0, "keine Strömung", "-")

    rel_k = k_mm / d_mm
    if re < RE_LAMINAR:
        lam, stroemung, name = 64.0 / re, "laminar", "Hagen-Poiseuille (64/Re)"
    else:
        stroemung = "turbulent" if re >= RE_TURBULENT else "Übergang"
        if verfahren == "colebrook":
            lam, name = reibungszahl_colebrook(re, rel_k), "Colebrook-White"
        else:
            lam, name = reibungszahl_swamee_jain(re, rel_k), "Swamee-Jain"

    dp = lam * (laenge / d) * rho * v * v / 2.0
    if not math.isfinite(dp):
        raise Eingabefehler("Druckverlust nicht darstellbar (Eingaben zu extrem)")
    return Ergebnis(rho, mu, v, re, lam, dp, stroemung, name)
