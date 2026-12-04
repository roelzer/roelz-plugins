"""Kommandozeile: python -m druckverlust -q 10 -d 50 -l 100 -k 0.05 -t 20"""
from __future__ import annotations

import argparse
import sys

from .rechner import METHODEN, berechne


def de(x: float, nachkomma: int) -> str:
    """Zahl im deutschen Format (Tausenderpunkt, Dezimalkomma)."""
    return f"{x:,.{nachkomma}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="python -m druckverlust",
        description="Druckverlust einer Wasserleitung nach Darcy-Weisbach.",
    )
    p.add_argument("-q", "--durchfluss", type=float, required=True, help="Durchfluss in m³/h")
    p.add_argument("-d", "--durchmesser", type=float, required=True, help="Innendurchmesser in mm")
    p.add_argument("-l", "--laenge", type=float, required=True, help="Rohrlänge in m")
    p.add_argument("-k", "--rauheit", type=float, required=True, help="absolute Rauheit in mm")
    p.add_argument("-t", "--temperatur", type=float, default=20.0, help="Wassertemperatur in °C (0-100, Standard 20)")
    p.add_argument("-m", "--methode", choices=METHODEN, default="colebrook", help="Reibungszahl-Ansatz")
    a = p.parse_args(argv)

    try:
        e = berechne(a.durchfluss, a.durchmesser, a.laenge, a.rauheit, a.temperatur, a.methode)
    except ValueError as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 2

    print(f"Stoffwerte Wasser {de(a.temperatur, 1)} °C: ρ = {de(e.dichte_kg_m3, 2)} kg/m³, "
          f"η = {de(e.viskositaet_pa_s * 1e3, 4)} mPa·s")
    print(f"Geschwindigkeit v  = {de(e.geschwindigkeit_m_s, 3)} m/s")
    print(f"Reynoldszahl   Re  = {de(e.reynolds, 0)}  ({e.stroemung})")
    print(f"Reibungszahl   λ   = {de(e.reibungszahl, 5)}  ({e.methode})")
    print(f"Druckverlust   Δp  = {de(e.druckverlust_pa, 1)} Pa")
    print(f"                   = {de(e.druckverlust_mbar, 2)} mbar")
    for h in e.hinweise:
        print(f"Hinweis: {h}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
