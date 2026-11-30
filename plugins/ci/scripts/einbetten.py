#!/usr/bin/env python3
"""Packt eine HTML-Seite (Routen-Seite, Brandbook, Farbblatt) in EINE Datei für das Handy: Bilder verkleinert und
eingebettet, Stylesheets, Skripte und Schriften inline. Prüft die Größe (Ziel unter 3 MB) und fremde Server.

Aufruf:  python3 einbetten.py <seite.html> <ziel.html> [--breite 1400] [--qualitaet 78] [--max-mb 3]

- Rasterbilder (PNG/JPEG/WebP) werden auf --breite verkleinert und als JPEG eingebettet; PNG mit echter Transparenz
  bleibt PNG. SVG wird unverändert eingebettet.
- Schriften (TTF/OTF/WOFF) werden auf die Zeichen der Seite verkleinert und als WOFF2 eingebettet (fontTools),
  ausschalten mit --ganze-schriften. Für die Lieferung (marke/schrift/) bleiben die vollen Dateien.
- Ein Verweis auf http(s):// in src, href (Stylesheet), url() oder @import ist ein FEHLER (Lieferdateien sind
  eigenständig, die Sperre blockt das auch).
Exit 0 = ok, 1 = zu groß oder fremde Server, 2 = Aufruf falsch.
"""

import argparse
import base64
import io
import mimetypes
import os
import re
import sys

from PIL import Image

RASTER = (".png", ".jpg", ".jpeg", ".webp")


ZEICHEN = None  # Zeichen der Seite, für Schrift-Teilmengen


def schrift_teilmenge(pfad):
    """Schrift auf die Zeichen der Seite (plus Grundlatein) verkleinern, als WOFF2. Variable Achsen bleiben."""
    try:
        from fontTools import subset
        from fontTools.ttLib import TTFont
    except ImportError:
        return None
    opt = subset.Options()
    opt.flavor = "woff2"
    try:
        import brotli  # noqa: F401
    except ImportError:
        opt.flavor = "woff"
    opt.layout_features = ["*"]
    opt.name_IDs = ["*"]  # Lizenzangaben (name-ID 13/14) bleiben drin
    opt.notdef_outline = True
    font = TTFont(pfad)
    s = subset.Subsetter(opt)
    zeichen = set(ZEICHEN or "") | set(chr(c) for c in range(0x20, 0x7f)) | set("äöüÄÖÜß–—„“‚‘·…€")
    s.populate(text="".join(zeichen))
    s.subset(font)
    puffer = io.BytesIO()
    font.flavor = opt.flavor
    font.save(puffer)
    return "data:font/%s;base64,%s" % (opt.flavor, base64.b64encode(puffer.getvalue()).decode())


def bild_daten(pfad, breite, qualitaet):
    ext = os.path.splitext(pfad)[1].lower()
    if ext in (".ttf", ".otf", ".woff", ".woff2") and ZEICHEN is not None:
        d = schrift_teilmenge(pfad)
        if d:
            return d
    if ext not in RASTER:
        typ = mimetypes.guess_type(pfad)[0] or "application/octet-stream"
        if ext == ".svg":
            typ = "image/svg+xml"
        elif ext in (".woff2", ".woff", ".ttf", ".otf"):
            typ = "font/" + ext[1:]
        return "data:%s;base64,%s" % (typ, base64.b64encode(open(pfad, "rb").read()).decode())
    im = Image.open(pfad)
    if im.width > breite:
        im = im.resize((breite, int(im.height * breite / im.width)), Image.LANCZOS)
    puffer = io.BytesIO()
    hat_alpha = im.mode in ("RGBA", "LA", "P") and im.convert("RGBA").getextrema()[3][0] < 250
    if hat_alpha:
        im.convert("RGBA").save(puffer, "PNG", optimize=True)
        typ = "image/png"
    else:
        im.convert("RGB").save(puffer, "JPEG", quality=qualitaet, optimize=True, progressive=True)
        typ = "image/jpeg"
    return "data:%s;base64,%s" % (typ, base64.b64encode(puffer.getvalue()).decode())


def einbetten(html_pfad, breite=1400, qualitaet=78, teilmenge=True):
    global ZEICHEN
    basis = os.path.dirname(os.path.abspath(html_pfad))
    text = open(html_pfad, encoding="utf-8").read()
    if teilmenge:
        import html as _h
        ZEICHEN = _h.unescape(re.sub(r"<(script|style)\b.*?</\1>|<[^>]+>", " ", text, flags=re.S | re.I))
    fehlt, fremd = [], []

    def aufloesen(ref, relativ_zu):
        if re.match(r"^(data:|#|mailto:|tel:)", ref):
            return None
        if re.match(r"^https?://|^//", ref):
            fremd.append(ref)
            return None
        p = os.path.normpath(os.path.join(relativ_zu, ref.split("?")[0].split("#")[0]))
        if not os.path.exists(p):
            fehlt.append(ref)
            return None
        return p

    def css_inline(css, relativ_zu):
        def url(m):
            p = aufloesen(m.group(2), relativ_zu)
            return "url(%s)" % bild_daten(p, breite, qualitaet) if p else m.group(0)
        css = re.sub(r"url\(\s*(['\"]?)([^)'\"]+)\1\s*\)", url, css)
        for imp in re.findall(r"@import\s+[\"']([^\"']+)[\"']\s*;", css):
            aufloesen(imp, relativ_zu)
        return css

    def link(m):
        tag = m.group(0)
        if not re.search(r"rel\s*=\s*[\"']?stylesheet", tag, re.I):
            return tag
        href = re.search(r"href\s*=\s*[\"']([^\"']+)", tag).group(1)
        p = aufloesen(href, basis)
        if not p:
            return tag
        return "<style>%s</style>" % css_inline(open(p, encoding="utf-8").read(), os.path.dirname(p))

    text = re.sub(r"<link\b[^>]*>", link, text, flags=re.I)

    def skript(m):
        p = aufloesen(m.group(2), basis)
        if not p:
            return m.group(0)
        inhalt = open(p, encoding="utf-8").read().replace("</script", "<\\/script")
        return "<script%s%s>%s</script>" % (m.group(1), m.group(3), inhalt)

    text = re.sub(r"<script\b([^>]*?)\s+src\s*=\s*[\"']([^\"']+)[\"']([^>]*)>\s*</script>", skript, text, flags=re.I)

    def src(m):
        p = aufloesen(m.group(3), basis)
        return "%s%s%s%s" % (m.group(1), m.group(2), bild_daten(p, breite, qualitaet) if p else m.group(3), m.group(2))

    text = re.sub(r"(\b(?:src|poster)\s*=\s*)([\"'])([^\"']+)\2", src, text, flags=re.I)
    text = re.sub(r"(<image\b[^>]*\bhref\s*=\s*)([\"'])([^\"']+)\2", src, text, flags=re.I)
    text = re.sub(r"<style\b([^>]*)>(.*?)</style>", lambda m: "<style%s>%s</style>" % (m.group(1), css_inline(m.group(2), basis)),
                  text, flags=re.I | re.S)
    text = re.sub(r"(style\s*=\s*\")([^\"]*url\([^\"]*)(\")", lambda m: m.group(1) + css_inline(m.group(2), basis) + m.group(3), text)
    return text, fehlt, fremd


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("seite")
    ap.add_argument("ziel")
    ap.add_argument("--breite", type=int, default=1400)
    ap.add_argument("--qualitaet", type=int, default=78)
    ap.add_argument("--max-mb", type=float, default=3.0)
    ap.add_argument("--ganze-schriften", action="store_true", help="Schriften nicht auf die Zeichen der Seite verkleinern")
    a = ap.parse_args(argv)
    text, fehlt, fremd = einbetten(a.seite, a.breite, a.qualitaet, not a.ganze_schriften)
    os.makedirs(os.path.dirname(os.path.abspath(a.ziel)), exist_ok=True)
    open(a.ziel, "w", encoding="utf-8").write(text)
    mb = os.path.getsize(a.ziel) / 1e6
    for f in fehlt:
        print("FEHLT:", f)
    for f in sorted(set(fremd)):
        print("FEHLER fremder Server:", f)
    print("%s: %.2f MB%s" % (a.ziel, mb, "" if mb <= a.max_mb else "  FEHLER: über %.0f MB – --breite kleiner (z. B. 1000) oder weniger Bilder" % a.max_mb))
    return 1 if (mb > a.max_mb or fremd) else 0


if __name__ == "__main__":
    sys.exit(main())
