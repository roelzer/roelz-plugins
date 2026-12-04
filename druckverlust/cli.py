"""Kommandozeile: python -m druckverlust --q 10 --d 50 --l 100 --k 0.05 --t 20"""
from __future__ import annotations

import argparse
import sys

from .rechner import Eingabefehler, berechne


def zahl(text: str) -> float:
    """Zahl mit Punkt oder Komma als Dezimaltrenner (z. B. '0,05')."""
    s = text.strip().replace("−", "-")
    if s.count(",") == 1 and "." not in s:
        s = s.replace(",", ".")
    try:
        wert = float(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"keine gültige Zahl: {text!r}") from None
    return wert


def _entschaerfen(text: str) -> str:
    """Nicht druckbare Zeichen (z. B. ANSI-Escapes) als \\x.. ausgeben."""
    return "".join(c if c.isprintable() or c == "\n" else repr(c)[1:-1] for c in text)


class _Parser(argparse.ArgumentParser):
    def error(self, message: str):  # type: ignore[override]
        super().error(_entschaerfen(message))


def _parser() -> argparse.ArgumentParser:
    p = _Parser(
        prog="druckverlust",
        description="Druckverlust in Rohrleitungen (Wasser) nach Darcy-Weisbach.",
    )
    p.add_argument("--q", "--durchfluss", dest="q", type=zahl, required=True, help="Durchfluss in m³/h")
    p.add_argument("--d", "--durchmesser", dest="d", type=zahl, required=True, help="Innendurchmesser in mm")
    p.add_argument("--l", "--laenge", dest="l", type=zahl, required=True, help="Rohrlänge in m")
    p.add_argument("--k", "--rauheit", dest="k", type=zahl, required=True, help="absolute Rauheit in mm")
    p.add_argument("--t", "--temperatur", dest="t", type=zahl, default=20.0, help="Wassertemperatur in °C (0–100, Standard 20)")
    p.add_argument(
        "--verfahren", choices=("colebrook", "swamee-jain"), default="colebrook",
        help="Reibungszahl: Colebrook-White (iterativ, Standard) oder Swamee-Jain (explizit)",
    )
    return p


def _fmt(x: float, nk: int) -> str:
    return f"{x:,.{nk}f}".replace(",", " ").replace(".", ",")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        e = berechne(args.q, args.d, args.l, args.k, args.t, args.verfahren)
    except Eingabefehler as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 2
    zeilen = [
        f"Dichte            {_fmt(e.dichte, 2)} kg/m³",
        f"Viskosität        {e.viskositaet * 1e3:.4f} mPa·s".replace(".", ","),
        f"Geschwindigkeit   {_fmt(e.geschwindigkeit, 3)} m/s",
        f"Reynoldszahl      {_fmt(e.reynolds, 0)} ({e.stroemung})",
        f"Reibungszahl λ    {e.reibungszahl:.5f} ({e.verfahren})".replace(".", ",", 1),
        f"Druckverlust      {_fmt(e.druckverlust_pa, 1)} Pa",
        f"                  {_fmt(e.druckverlust_mbar, 2)} mbar",
    ]
    if e.stroemung == "Übergang":
        zeilen.append("Hinweis: Übergangsbereich 2300 ≤ Re < 4000 – Reibungszahl unsicher.")
    print("\n".join(zeilen))
    return 0
