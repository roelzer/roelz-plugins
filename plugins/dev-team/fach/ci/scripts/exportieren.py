#!/usr/bin/env python3
"""Logo-Satz exportieren: Master-SVGs → marke/logo/ (druck, digital, office, favicon) per Inkscape-CLI.

Aufruf:
  python3 exportieren.py <quelle> <marke-ordner> [--grund "#f3efe6"] [--schwarz "#1d1d1b"]

<quelle> enthält die geprüften Master (farbig): logo-quer.svg, logo-zeichen.svg, optional logo-gestapelt.svg.
Daraus entstehen je Variante die Fassungen farbig, schwarz und weiß (alle Farben ersetzt, Aussparungen bleiben)
und je Fassung:
  logo/digital/<stamm>.svg (Plain-SVG, Text in Pfaden), <stamm>-512/1024/2048.png (transparent)
  logo/druck/<stamm>.pdf und .eps (Vektor, Text in Pfaden)
  logo/office/<stamm>-2000.png (für Word und PowerPoint)
  logo/favicon/ favicon.svg, favicon.ico (16/32/48), favicon-32.png, apple-touch-icon.png (180, deckend),
                icon-192.png, icon-512.png, site.webmanifest-Ausschnitt
Voraussetzung: Inkscape 1.x (`inkscape --version`; fehlt es: `apt-get update && apt-get install -y inkscape`,
unter Windows `winget install Inkscape.Inkscape`). Ohne Inkscape weicht das Skript auf cairosvg aus (pip install
cairosvg) – dann ohne Text-in-Pfade, darum muss logo_pruefen.py vorher grün sein (kein <text>).
Danach: python3 logo_pruefen.py --paket <marke-ordner>.
"""

import argparse
import io
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

PNG_BREITEN = (512, 1024, 2048)


def umfaerben(svg, farbe):
    """Ersetzt jede Füll- und Strichfarbe (außer none/transparent/url) durch eine Farbe."""
    def ersetze(m):
        wert = m.group(2).strip().lower()
        if wert in ("none", "transparent") or wert.startswith("url("):
            return m.group(0)
        return m.group(1) + farbe + m.group(3)
    svg = re.sub(r'((?:fill|stroke|stop-color)\s*=\s*["\'])([^"\']+)(["\'])', ersetze, svg, flags=re.I)
    svg = re.sub(r'((?:fill|stroke|stop-color)\s*:\s*)([^;"\']+)(;|"|\')', ersetze, svg, flags=re.I)
    # Formen ohne Füllangabe sind schwarz – Farbe an die Wurzel hängen, damit sie mitwechseln
    if not re.search(r'<svg[^>]*\sfill\s*=', svg, re.I):
        svg = re.sub(r"<svg\b", '<svg fill="%s"' % farbe, svg, count=1, flags=re.I)
    return svg


class Werkzeug:
    def __init__(self):
        self.ink = shutil.which("inkscape")
        if not self.ink:
            try:
                import cairosvg  # noqa: F401
            except (ImportError, OSError):
                print("Inkscape fehlt (apt-get update && apt-get install -y inkscape) und cairosvg auch (pip install cairosvg).")
                sys.exit(2)
            print("HINWEIS: Inkscape fehlt, nutze cairosvg (ohne Text-in-Pfade).")

    def export(self, ein, aus, breite=None, hoehe=None):
        art = os.path.splitext(aus)[1][1:].lower()
        if self.ink:
            befehl = [self.ink, ein, "--export-filename=" + aus, "--export-text-to-path"]
            if art == "svg":
                befehl += ["--export-plain-svg"]
            if breite:
                befehl += ["-w", str(breite)]
            if hoehe:
                befehl += ["-h", str(hoehe)]
            r = subprocess.run(befehl, capture_output=True, text=True)
            if r.returncode or not os.path.exists(aus):
                raise RuntimeError("Inkscape: %s → %s fehlgeschlagen: %s" % (ein, aus, r.stderr[-300:]))
            return
        import cairosvg
        quelle = open(ein, "rb").read()
        fn = {"svg": None, "pdf": cairosvg.svg2pdf, "eps": cairosvg.svg2eps, "png": cairosvg.svg2png}[art]
        if fn is None:
            shutil.copy(ein, aus)
        else:
            fn(bytestring=quelle, write_to=aus, output_width=breite, output_height=hoehe)


def quadrat_png(w, svg_pfad, px, grund=None, rand=0.0):
    """Zeichen quadratisch auf px × px, optional deckender Grund und Rand (Anteil)."""
    from PIL import Image
    tmp = svg_pfad + ".%d.png" % px
    innen = max(1, int(px * (1 - 2 * rand)))
    w.export(svg_pfad, tmp, breite=innen)
    bild = Image.open(tmp).convert("RGBA")
    if bild.height > innen:
        bild = bild.resize((max(1, int(bild.width * innen / bild.height)), innen), Image.LANCZOS)
    os.remove(tmp)
    leinwand = Image.new("RGBA", (px, px), grund or (0, 0, 0, 0))
    leinwand.paste(bild, ((px - bild.width) // 2, (px - bild.height) // 2), bild)
    return leinwand


def hex_rgba(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("quelle")
    ap.add_argument("marke")
    ap.add_argument("--grund", default="#ffffff", help="deckender Grund für apple-touch-icon und Android-Icons")
    ap.add_argument("--schwarz", default="#000000", help="Schwarz der Schwarz-Fassung (z. B. Tinte der Marke)")
    a = ap.parse_args(argv)

    master = {}
    for v in ("quer", "gestapelt", "zeichen", "klein"):   # klein: vereinfachte Fassung für 16 bis 32 px, wenn es sie gibt
        p = os.path.join(a.quelle, "logo-%s.svg" % v)
        if os.path.exists(p):
            master[v] = open(p, encoding="utf-8").read()
    for pflicht in ("quer", "zeichen"):
        if pflicht not in master:
            print("Fehlt:", os.path.join(a.quelle, "logo-%s.svg" % pflicht))
            return 2
    w = Werkzeug()
    ordner = {n: os.path.join(a.marke, "logo", n) for n in ("digital", "druck", "office", "favicon", "_quelle")}
    for o in ordner.values():
        os.makedirs(o, exist_ok=True)
    zahl, lauf = 0, []
    # Jede Datei ist ein eigener Inkscape-Aufruf: vier zugleich statt nacheinander (3.93, vorher 19 s)
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as reihe:
        for v, svg in master.items():
            for fassung, text in (("farbig", svg), ("schwarz", umfaerben(svg, a.schwarz)), ("weiss", umfaerben(svg, "#ffffff"))):
                stamm = "logo-%s-%s" % (v, fassung)
                q = os.path.join(ordner["_quelle"], stamm + ".svg")
                open(q, "w", encoding="utf-8").write(text)
                ziele = [(os.path.join(ordner["digital"], stamm + ".svg"), None)]
                ziele += [(os.path.join(ordner["digital"], "%s-%d.png" % (stamm, b)), b) for b in PNG_BREITEN]
                ziele += [(os.path.join(ordner["druck"], stamm + e), None) for e in (".pdf", ".eps")]
                ziele += [(os.path.join(ordner["office"], stamm + "-2000.png"), 2000)]
                lauf += [reihe.submit(w.export, q, z, breite=b) if b else reihe.submit(w.export, q, z) for z, b in ziele]
                zahl += len(ziele)
    for l in lauf:
        l.result()      # Fehler nicht verschlucken
    # Favicon-Satz aus dem Zeichen
    z = os.path.join(ordner["_quelle"], "logo-zeichen-farbig.svg")
    shutil.copy(os.path.join(ordner["digital"], "logo-zeichen-farbig.svg"), os.path.join(ordner["favicon"], "favicon.svg"))
    if "klein" in master:   # Browser nehmen das SVG vor dem PNG und zeigen es winzig
        shutil.copy(os.path.join(ordner["digital"], "logo-klein-farbig.svg"), os.path.join(ordner["favicon"], "favicon.svg"))
    from PIL import Image
    zk = os.path.join(ordner["_quelle"], "logo-klein-farbig.svg") if "klein" in master else z
    klein = [quadrat_png(w, zk if px <= 32 else z, px) for px in (16, 32, 48)]
    klein[1].save(os.path.join(ordner["favicon"], "favicon-32.png"))
    klein[2].save(os.path.join(ordner["favicon"], "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)],
                  append_images=klein[:2])
    grund = hex_rgba(a.grund)
    quadrat_png(w, z, 180, grund, 0.14).convert("RGB").save(os.path.join(ordner["favicon"], "apple-touch-icon.png"))
    quadrat_png(w, z, 192, grund, 0.18).save(os.path.join(ordner["favicon"], "icon-192.png"))
    quadrat_png(w, z, 512, grund, 0.18).save(os.path.join(ordner["favicon"], "icon-512.png"))
    open(os.path.join(ordner["favicon"], "einbinden.html"), "w", encoding="utf-8").write(
        '<link rel="icon" href="/favicon.ico" sizes="48x48">\n<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<!-- Manifest: icons icon-192.png und icon-512.png -->\n')
    zahl += 7
    shutil.rmtree(ordner["_quelle"])
    print("%d Dateien in %s/logo (%s)" % (zahl, a.marke, "Inkscape" if w.ink else "cairosvg"))
    print("Weiter: python3 logo_pruefen.py %s/logo/digital  und  --paket %s" % (a.marke, a.marke))
    return 0


if __name__ == "__main__":
    sys.exit(main())
