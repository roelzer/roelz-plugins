#!/usr/bin/env python3
"""Wortzeichen setzen: Text in einer OFL-Schrift → SVG-Pfade (kein <text>), mit Achsen, Laufweite und Kerning von Hand.

Aufruf:
  python3 wortzeichen.py <schrift.ttf> "HOLZMANN" <ziel.svg> [--achsen wght=650,wdth=112] [--laufweite 40]
                         [--paar "LZ=-30,AN=10"] [--farbe "#1f2326"] [--json glyphen.json]

- Formt mit HarfBuzz (pip install uharfbuzz): Kerning und Ligaturen der Schrift gelten, dann deine Korrekturen.
- --laufweite in Einheiten der Schrift (1000 bzw. 2048 je Geviert) zwischen allen Buchstaben, --paar je Buchstabenpaar.
- Variable Schriften: --achsen setzt die Instanz (fontTools.varLib.instancer).
- --json schreibt die Lage jedes Buchstabens (x, Breite, Grundlinie, Versalhöhe), damit du ein eigenes Detail
  (Ausschnitt, Fuge, gekürzter Strich) gezielt in die Pfade bauen kannst.
Ergebnis: SVG mit viewBox, ein <path> je Buchstabe (id = Buchstabe + Nummer), fill-rule nonzero.
Das ist der Rohsatz – das Detail und die optischen Korrekturen kommen danach von Hand (handwerk.md 3).
"""

import argparse
import json
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def instanz(pfad, achsen):
    font = TTFont(pfad)
    if achsen and "fvar" in font:
        from fontTools.varLib import instancer
        font = instancer.instantiateVariableFont(font, achsen)
    return font


def formen(pfad, text, achsen):
    import uharfbuzz as hb
    blob = hb.Blob.from_file_path(pfad)
    face = hb.Face(blob)
    f = hb.Font(face)
    if achsen:
        f.set_variations(achsen)
    puffer = hb.Buffer()
    puffer.add_str(text)
    puffer.guess_segment_properties()
    hb.shape(f, puffer, {"kern": True, "liga": True})
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset, i.cluster) for i, p in zip(puffer.glyph_infos, puffer.glyph_positions)]


def setzen(pfad, text, achsen=None, laufweite=0, paare=None, farbe="#000000"):
    font = instanz(pfad, achsen)
    glyphset = font.getGlyphSet()
    order = font.getGlyphOrder()
    upm = font["head"].unitsPerEm
    os2 = font["OS/2"]
    versal = getattr(os2, "sCapHeight", 0) or int(upm * 0.7)
    x, teile, lage = 0, [], []
    gl = formen(pfad, text, achsen)
    for n, (gid, vor, dx, dy, cl) in enumerate(gl):
        name = order[gid]
        zeichen = text[cl] if cl < len(text) else "?"
        pen = SVGPathPen(glyphset, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
        glyphset[name].draw(TransformPen(pen, (1, 0, 0, -1, x + dx, -dy)))
        d = pen.getCommands()
        if d:
            teile.append('<path id="%s%d" d="%s"/>' % (zeichen if zeichen.isalnum() else "g", n, d))
        lage.append({"zeichen": zeichen, "x": x + dx, "breite": vor})
        x += vor
        if n + 1 < len(gl):
            x += laufweite
            nxt = text[gl[n + 1][4]] if gl[n + 1][4] < len(text) else ""
            x += (paare or {}).get(zeichen + nxt, 0)
    # Rahmen aus den echten Konturen (Versalhöhe bis Grundlinie, plus Unterlängen falls vorhanden)
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(glyphset)
    xx = 0
    for n, (gid, vor, dx, dy, cl) in enumerate(gl):
        glyphset[order[gid]].draw(TransformPen(bp, (1, 0, 0, 1, xx + dx, dy)))
        xx += vor + (laufweite if n + 1 < len(gl) else 0)
        if n + 1 < len(gl):
            nxt = text[gl[n + 1][4]] if gl[n + 1][4] < len(text) else ""
            xx += (paare or {}).get(text[cl] + nxt, 0)
    x0, y0, x1, y1 = bp.bounds
    vb = (round(x0, 1), round(-y1, 1), round(x1 - x0, 1), round(y1 - y0, 1))
    svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s %s %s %s"><g fill="%s">%s</g></svg>\n' % (*vb, farbe, "".join(teile))
    return svg, {"upm": upm, "versalhoehe": versal, "grundlinie": 0, "viewBox": vb, "buchstaben": lage}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("schrift")
    ap.add_argument("text")
    ap.add_argument("ziel")
    ap.add_argument("--achsen", default="")
    ap.add_argument("--laufweite", type=float, default=0)
    ap.add_argument("--paar", default="")
    ap.add_argument("--farbe", default="#000000")
    ap.add_argument("--json")
    a = ap.parse_args(argv)
    achsen = {k: float(v) for k, v in (x.split("=") for x in a.achsen.split(",") if "=" in x)}
    paare = {k: float(v) for k, v in (x.split("=") for x in a.paar.split(",") if "=" in x)}
    try:
        svg, info = setzen(a.schrift, a.text, achsen, a.laufweite, paare, a.farbe)
    except ImportError:
        print("uharfbuzz fehlt: pip install uharfbuzz")
        return 2
    open(a.ziel, "w", encoding="utf-8").write(svg)
    if a.json:
        json.dump(info, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s: %d Buchstaben, viewBox %s" % (a.ziel, len(info["buchstaben"]), " ".join(map(str, info["viewBox"]))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
