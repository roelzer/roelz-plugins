"""Kommandozeile: python -m druckverlust --q 10 --d 50 --l 100 --k 0.05 --t 20"""
from __future__ import annotations

import argparse
import math
import re
import sys

from .rechner import Eingabefehler, berechne


# "1.000" / "1,000": im Deutschen Tausendertrennung, im Englischen Dezimal → ablehnen
_MEHRDEUTIG = re.compile(r"^[+-]?[1-9]\d{0,2}[.,]\d{3}$")

# ASCII-Ersatz, falls das Terminal die Zeichen nicht darstellen kann (z. B. cp850, ASCII)
_ASCII = str.maketrans({
    "³": "3", "λ": "lambda", "·": "*", "\u202f": " ", "≤": "<=", "–": "-", "°": " Grad ",
    "ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss",
})


def _ausgeben(text: str, stream=None) -> None:
    stream = stream or sys.stdout
    enc = getattr(stream, "encoding", None) or "utf-8"
    try:
        text.encode(enc)
    except (UnicodeEncodeError, LookupError):
        text = text.translate(_ASCII).encode(enc, "replace").decode(enc)
    print(text, file=stream)


def _robuste_streams() -> None:
    """argparse-Hilfe/-Fehler sollen bei Nicht-UTF-8-Terminals nicht abstürzen."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def zahl(text: str) -> float:
    """Zahl mit Punkt oder Komma als Dezimaltrenner (z. B. '0,05')."""
    s = text.strip().replace("−", "-")
    if _MEHRDEUTIG.match(s):
        raise argparse.ArgumentTypeError(
            f"mehrdeutig: {text!r} (Tausender oder Dezimal?) – bitte ohne Trennzeichen "
            "oder mit anderer Stellenzahl schreiben, z. B. 1000 oder 1,0"
        )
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
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        # "-0,5" oder "-1e3" als negative Zahl erkennen, nicht als Option
        self._negative_number_matcher = re.compile(r"^-(\d[\d.,_]*|[.,]\d+)([eE][-+]?\d+)?$")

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


def _fmt(x: float, stellen: int = 5) -> str:
    """Mindestens `stellen` signifikante Ziffern, deutsch formatiert; Extremwerte wissenschaftlich."""
    if x == 0:
        return "0"
    a = abs(x)
    if a >= 1e15 or a < 1e-6:
        return f"{x:.{stellen - 1}e}".replace(".", ",")
    nk = max(0, stellen - 1 - math.floor(math.log10(a)))
    return f"{x:,.{nk}f}".replace(",", "\u202f").replace(".", ",")


def main(argv: list[str] | None = None) -> int:
    _robuste_streams()
    args = _parser().parse_args(argv)
    try:
        e = berechne(args.q, args.d, args.l, args.k, args.t, args.verfahren)
    except Eingabefehler as exc:
        _ausgeben(f"Fehler: {exc}", sys.stderr)
        return 2
    zeilen = [
        f"Dichte            {_fmt(e.dichte)} kg/m³",
        f"Viskosität        {_fmt(e.viskositaet * 1e3)} mPa·s",
        f"Geschwindigkeit   {_fmt(e.geschwindigkeit)} m/s",
        f"Reynoldszahl      {_fmt(e.reynolds)} ({e.stroemung})",
        f"Reibungszahl λ    {_fmt(e.reibungszahl)} ({e.verfahren})",
        f"Druckverlust      {_fmt(e.druckverlust_pa)} Pa",
        f"                  {_fmt(e.druckverlust_mbar)} mbar",
    ]
    if e.stroemung == "Übergang":
        zeilen.append("Hinweis: Übergangsbereich 2300 ≤ Re < 4000 – Reibungszahl unsicher.")
    if args.k / args.d > 0.05:
        zeilen.append("Hinweis: relative Rauheit k/d > 0,05 – außerhalb des Gültigkeitsbereichs von Colebrook/Moody.")
    _ausgeben("\n".join(zeilen))
    return 0
