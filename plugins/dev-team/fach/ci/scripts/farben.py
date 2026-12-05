#!/usr/bin/env python3
"""Farbsystem des CI-Bauers: Palette → OKLCH-Stufen, HEX/RGB/CMYK, WCAG-Kontrastmatrix (JSON + HTML).

Aufruf:
  python3 farben.py --farbe "Eiche=#8a5a2b:Holz der eigenen Werkstatt" --farbe "Tinte=#1f2326" \
                    [--icc PSOcoated_v3.icc] [--ziel ci/<name>/marke/farben]

  Je Farbe: Name=HEX und optional :Herkunft (woher die Farbe kommt – Pflicht im Brandbook).
  Ergebnis: farben.json (für tokens.py und logo_pruefen.py --palette) und farben.html (Matrix, am Handy lesbar).

CMYK: Mit --icc (z. B. PSO Coated v3 / FOGRA51 oder PSO Uncoated v3 / FOGRA52, kostenlos bei der ECI) rechnet
Pillow/LittleCMS farbmetrisch. Ohne Profil steht eine einfache Näherung da, ausdrücklich als solche markiert.
Pantone/RAL: keine Werte aus dem Skript – am Farbfächer bestimmen (wissen/farbe.md).
Kontrast nach WCAG 2.2: Text 4,5:1, große Schrift und Grafik 3:1. Logos selbst sind ausgenommen (1.4.3),
die Markenfarbe als Text- oder Knopffarbe nicht.
"""

import argparse
import html
import json
import math
import os
import sys

STUFEN = [(50, 0.97), (100, 0.93), (200, 0.87), (300, 0.79), (400, 0.70), (500, 0.61),
          (600, 0.52), (700, 0.44), (800, 0.36), (900, 0.28), (950, 0.21)]


# ---------------------------------------------------------------- Umrechnung (Björn Ottosson, OKLab)

def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError("keine HEX-Farbe: #" + h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gamma(c):
    return 255.0 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055)


def rgb_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    C = math.hypot(A, B)
    H = math.degrees(math.atan2(B, A)) % 360
    return L, C, H


def oklch_rgb_lin(L, C, H):
    A, B = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklch_rgb(L, C, H):
    """OKLCH → sRGB, Chroma wird bis in den Farbraum zurückgenommen (Farbton und Helligkeit bleiben)."""
    lo, hi = 0.0, C
    lin = oklch_rgb_lin(L, C, H)
    if all(-1e-4 <= c <= 1 + 1e-4 for c in lin):
        return tuple(_gamma(max(0, min(1, c))) for c in lin)
    for _ in range(25):
        mid = (lo + hi) / 2
        lin = oklch_rgb_lin(L, mid, H)
        if all(-1e-4 <= c <= 1 + 1e-4 for c in lin):
            lo = mid
        else:
            hi = mid
    return tuple(_gamma(max(0, min(1, c))) for c in oklch_rgb_lin(L, lo, H))


def oklch_text(L, C, H):
    return "oklch(%.1f%% %.3f %.1f)" % (L * 100, C, H)


def luminanz(rgb):
    r, g, b = (_lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def kontrast(a, b):
    la, lb = luminanz(a), luminanz(b)
    hell, dunkel = max(la, lb), min(la, lb)
    return (hell + 0.05) / (dunkel + 0.05)


def bewertung(k):
    if k >= 7:
        return "AAA"
    if k >= 4.5:
        return "Text"
    if k >= 3:
        return "groß/Grafik"
    return "nein"


def cmyk_naeherung(rgb):
    r, g, b = (c / 255.0 for c in rgb)
    k = 1 - max(r, g, b)
    if k >= 1:
        return (0, 0, 0, 100)
    c, m, y = ((1 - x - k) / (1 - k) for x in (r, g, b))
    return tuple(int(round(v * 100)) for v in (c, m, y, k))


def cmyk_profil(rgbs, icc):
    from PIL import Image, ImageCms
    srgb = ImageCms.createProfile("sRGB")
    ziel = ImageCms.getOpenProfile(icc)
    t = ImageCms.buildTransform(srgb, ziel, "RGB", "CMYK", renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC)
    bild = Image.new("RGB", (len(rgbs), 1))
    bild.putdata([tuple(int(c) for c in x) for x in rgbs])
    aus = ImageCms.applyTransform(bild, t)
    return [tuple(int(round(v / 2.55)) for v in px) for px in aus.getdata()]


# ---------------------------------------------------------------- KI-Paletten (klischees.md F8)

# OKLCH-Bereiche (L 0–1, C, H in Grad). Geeicht an den Paletten, die der unabhängige Kritiker in c1/c2 als F8
# „Creme + Terrakotta“ erkannte (Ahorn/Kirsche/Nussbaum, Kartei-Rosa/Reiter-Rot/Aktenschrank).
F8_BEREICHE = {
    "Creme/Rosa": lambda L, C, H: L >= 0.86 and 0.012 <= C <= 0.07 and 20 <= H <= 100,
    "Terrakotta/Ziegelrot": lambda L, C, H: 0.45 <= L <= 0.72 and 0.08 <= C <= 0.20 and 20 <= H <= 55,
    "Dunkelbraun/-grün": lambda L, C, H: L <= 0.40 and 0.012 <= C <= 0.10 and (30 <= H <= 90 or 120 <= H <= 200),
}


def ki_palette(farben):
    """Warnungen, wenn die Palette auf einer KI-Standardpalette liegt (F8). farben: Liste mit 'oklch_werte'."""
    treffer = {}
    for f in farben:
        L, C, H = f["oklch_werte"]
        for name, test in F8_BEREICHE.items():
            if test(L, C, H):
                treffer.setdefault(name, []).append(f["name"])
    if len(treffer) == len(F8_BEREICHE):
        return ["F8 KI-Palette „Creme + Terrakotta + Dunkelbraun/-grün“ (%s) – das ist der Einheitslook aus Logo-Generatoren "
                "und Holz-/Praxis-Branchenstandard. Eine der drei Farben aus einem anderen Material oder Ort nehmen "
                "(farbe.md, klischees.md F8)." % "; ".join("%s: %s" % (k, ", ".join(v)) for k, v in treffer.items())]
    return []


# ---------------------------------------------------------------- Aufbau

def palette(eintraege, icc=None):
    farben = []
    for e in eintraege:
        name, _, rest = e.partition("=")
        hexwert, _, herkunft = rest.partition(":")
        rgb = hex_rgb(hexwert)
        L, C, H = rgb_oklch(rgb)
        stufen = []
        for nr, ziel_l in STUFEN:
            # Chroma zu den Rändern hin zurücknehmen, sonst werden helle Stufen grell und dunkle schmutzig
            faktor = 1 - abs(ziel_l - 0.6) * 0.9
            srgb = oklch_rgb(ziel_l, C * max(0.15, faktor), H)
            stufen.append({"stufe": nr, "hex": rgb_hex(srgb), "oklch": oklch_text(ziel_l, C * max(0.15, faktor), H)})
        farben.append({"name": name.strip(), "hex": rgb_hex(rgb), "rgb": list(rgb), "oklch": oklch_text(L, C, H),
                       "oklch_werte": [round(L, 4), round(C, 4), round(H, 2)], "herkunft": herkunft.strip() or None,
                       "stufen": stufen})
    alle = [f["rgb"] for f in farben]
    if icc:
        werte = cmyk_profil(alle, icc)
        for f, w in zip(farben, werte):
            f["cmyk"] = list(w)
            f["cmyk_quelle"] = os.path.basename(icc) + " (relativ farbmetrisch)"
    else:
        for f in farben:
            f["cmyk"] = list(cmyk_naeherung(f["rgb"]))
            f["cmyk_quelle"] = "NÄHERUNG ohne Profil – vor dem Druck mit PSO Coated v3 (FOGRA51) bzw. Uncoated v3 umrechnen"
    for f in farben:
        f["sonderfarbe"] = "Pantone/RAL am Farbfächer bestimmen (keine Skript-Werte)"
    return farben


def matrix(farben):
    paare = [(f["name"], tuple(f["rgb"])) for f in farben] + [("Weiß", (255, 255, 255)), ("Schwarz", (0, 0, 0))]
    zeilen = []
    for n1, c1 in paare:
        for n2, c2 in paare:
            if n1 == n2:
                continue
            k = kontrast(c1, c2)
            zeilen.append({"vorder": n1, "hinter": n2, "kontrast": round(k, 2), "taugt": bewertung(k)})
    return zeilen


def seite(farben, mat):
    def kachel(f):
        stufen = "".join('<span style="background:%s" title="%s %s"></span>' % (s["hex"], s["stufe"], s["hex"]) for s in f["stufen"])
        return ('<article><div class="gross" style="background:%s"></div><h2>%s</h2>'
                '<p class="werte">%s · RGB %s · %s<br>CMYK %s<br><small>%s</small></p>'
                '<p class="herkunft">%s</p><div class="stufen">%s</div></article>') % (
            f["hex"], html.escape(f["name"]), f["hex"], " ".join(map(str, f["rgb"])), f["oklch"],
            " ".join(map(str, f["cmyk"])), html.escape(f["cmyk_quelle"]),
            html.escape(f["herkunft"] or "Herkunft fehlt – im Brandbook nachtragen"), stufen)
    namen = [f["name"] for f in farben] + ["Weiß", "Schwarz"]
    hexe = {f["name"]: f["hex"] for f in farben}
    hexe.update({"Weiß": "#ffffff", "Schwarz": "#000000"})
    nach = {(m["vorder"], m["hinter"]): m for m in mat}
    kopf = "<tr><th>Text ↓ / Grund →</th>" + "".join("<th>%s</th>" % html.escape(n) for n in namen) + "</tr>"
    rumpf = ""
    for v in namen:
        rumpf += "<tr><th>%s</th>" % html.escape(v)
        for h in namen:
            if v == h:
                rumpf += "<td></td>"
                continue
            m = nach[(v, h)]
            rumpf += '<td style="background:%s;color:%s" class="%s">Aa<br><small>%.1f · %s</small></td>' % (
                hexe[h], hexe[v], "schlecht" if m["taugt"] == "nein" else "", m["kontrast"], m["taugt"])
        rumpf += "</tr>"
    return """<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Farben</title><style>
body{margin:0;padding:16px;font:15px/1.45 system-ui,sans-serif;background:#f6f5f2;color:#1a1a1a}
main{max-width:980px;margin:auto}.raster{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
article{background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px #0002}.gross{height:120px}
h2{margin:12px 14px 4px;font-size:18px}.werte,.herkunft{margin:4px 14px;font-size:13px}.herkunft{color:#555;font-style:italic}
.stufen{display:flex;margin:10px 0 0}.stufen span{flex:1;height:28px}
.tab{overflow-x:auto;margin-top:24px}table{border-collapse:collapse;font-size:13px}th,td{padding:8px 10px;text-align:center;border:1px solid #0001}
td.schlecht small{text-decoration:line-through}small{opacity:.85}
</style></head><body><main><h1>Farben</h1><div class="raster">%s</div>
<h2>Kontrast nach WCAG 2.2</h2><p>Text ab 4,5:1, große Schrift und Grafik ab 3:1. Das Logo selbst ist vom Kontrastgebot ausgenommen, die Markenfarbe als Text- oder Knopffarbe nicht.</p>
<div class="tab"><table>%s%s</table></div></main></body></html>""" % ("".join(kachel(f) for f in farben), kopf, rumpf)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--farbe", action="append", required=True, help='"Name=#hex:Herkunft"')
    ap.add_argument("--icc", help="ICC-Profil für CMYK (PSO Coated v3 / Uncoated v3)")
    ap.add_argument("--ziel", default=".")
    a = ap.parse_args(argv)
    try:
        farben = palette(a.farbe, a.icc)
    except ValueError as e:
        print("Fehler:", e)
        return 2
    mat = matrix(farben)
    os.makedirs(a.ziel, exist_ok=True)
    warnungen = ki_palette(farben)
    daten = {"farben": farben, "kontrast": mat, "warnungen": warnungen,
             "hinweis": "CMYK ohne Profil ist eine Näherung; Pantone/RAL am Fächer bestimmen."}
    json.dump(daten, open(os.path.join(a.ziel, "farben.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(a.ziel, "farben.html"), "w", encoding="utf-8").write(seite(farben, mat))
    for f in farben:
        print("%-12s %s  %s  CMYK %s%s" % (f["name"], f["hex"], f["oklch"], f["cmyk"], "" if a.icc else " (Näherung)"))
        if not f["herkunft"]:
            print("   HINWEIS: Herkunft fehlt (Name=#hex:Herkunft)")
    for w in warnungen:
        print("WARNUNG:", w)
    text_ok = [m for m in mat if m["taugt"] in ("Text", "AAA") and m["hinter"] in ("Weiß",)]
    print("Als Text auf Weiß tauglich:", ", ".join(m["vorder"] for m in text_ok) or "keine")
    print("→", os.path.join(a.ziel, "farben.json"), "und farben.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
