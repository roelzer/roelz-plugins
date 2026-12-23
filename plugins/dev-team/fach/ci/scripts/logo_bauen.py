#!/usr/bin/env python3
"""Vom gezeichneten Zeichen zum fertigen kleinen Paket. Du zeichnest nur die SVGs, alles andere kommt von hier.

  logo_bauen.py blatt <marke.json>   Vergleichsblatt der Entwürfe (groß, mit Name, 64/32/16 px, negativ) → arbeit/richtungen/blatt.jpg
  logo_bauen.py paket <marke.json>   Logo-Satz, Druckdaten, Anwendungen auf echtem Foto, Übersicht

marke.json liegt in ci/<name>/ (Pfade darin relativ dazu):
{ "name": "Radwerk Brunner", "zeile": "Fahrräder · Reparatur",
  "schrift": "arbeit/material/schriften/fraunces-700.ttf", "schrift2": "….ttf", "laufweite": 0, "schreibweise": "Radwerk Brunner",
  "farben": {"dunkel": "#1f3a2e", "akzent": "#e8622a", "hell": "#f4efe4"},
  "entwuerfe": [{"svg": "arbeit/richtungen/a.svg", "titel": "Rad im B"}, …],        // nur für blatt; "schrift" je Entwurf möglich
  "zeichen": "arbeit/zeichen.svg", "klein": "arbeit/zeichen-klein.svg",             // Zeichen farbig; klein nur, wenn 16 px es braucht
  "zeichen_negativ": "….svg",                                                      // sonst automatisch einfarbig hell
  "anordnung": "quer|gestapelt",                                                    // Hauptfassung, die andere entsteht auch
  "anwendungen": [
    {"art": "karte", "zeilen": ["[Vorname Name]", "[Telefon]", "[Adresse]"], "grund": "dunkel", "auf": "arbeit/material/material/holz.jpg"},
    {"art": "schild", "mass": [1600, 500], "grund": "dunkel", "foto": "arbeit/material/ort.jpg", "ecken": [[x,y],[x,y],[x,y],[x,y]], "dicke": 14},
    {"art": "etikett", "mass": [90, 90], "form": "rund|eckig", "umbruch": true, "grund": "hell", "zeilen": ["Ziegenfrischkäse", "[Gewicht] · [Mindesthaltbarkeit]"], "foto": …, "ecken": …},
    {"art": "eigen", "name": "schuerze", "svg": "arbeit/schuerze.svg", "mass": [300, 200], "foto": …, "ecken": …} ] }

Maße in mm. ecken = oben links, oben rechts, unten rechts, unten links im Foto (Pixel). Ohne "foto" liegt die Anwendung auf "auf" (Material
von oben) oder auf einem ruhigen Grund. Jede Druckdatei gibt es als SVG und PDF mit Text in Pfaden und 3 mm Beschnitt; willst du die
Anordnung ändern, bearbeite marke/druck/<name>.svg und setz bei der Anwendung "art": "eigen", "svg": "<diese Datei>".
Zeichnungen in den Markenfarben schreiben, damit Schwarz- und Weißfassung stimmen. paket prüft die Logos gleich mit (logo_pruefen.py,
P0 beheben) und legt die Bilder für den Blindtest nach arbeit/blindtest/bilder/.
"""
import io, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
for _k in (sys.stdout, sys.stderr):   # Windows-Konsole
    if hasattr(_k, "reconfigure"):
        _k.reconfigure(encoding="utf-8", errors="replace")


def bereit():
    fehlt = [p for m, p in (("cairosvg", "cairosvg"), ("uharfbuzz", "uharfbuzz"), ("fontTools", "fonttools"), ("PIL", "pillow"), ("numpy", "numpy"), ("scipy", "scipy")) if __import__("importlib.util").util.find_spec(m) is None]
    if fehlt and subprocess.run([sys.executable, "-m", "pip", "install", "-q", *fehlt], capture_output=True).returncode:
        sys.exit(f"Es fehlen Python-Pakete, bitte installieren: pip install {' '.join(fehlt)}")
    try:
        import cairosvg  # noqa: F401 – das Paket allein genügt nicht, es braucht die Cairo-Bibliothek
    except (ImportError, OSError):
        sys.exit("cairosvg findet die Cairo-Bibliothek nicht (unter Windows: GTK-Laufzeit installieren, winget install tschoonj.GTKForWindows; Linux: apt install libcairo2). "
                 "Solange gilt der Weg von Hand in fach/ci/wissen/handwerk.md.")


# ---------- SVG-Bausteine: (inhalt, x, y, breite, hoehe)
def teil(svg):
    vb = re.search(r'viewBox\s*=\s*["\']([^"\']+)', svg)
    if not vb:
        sys.exit("Ein SVG hat keine viewBox – bitte ergänzen.")
    x, y, b, h = map(float, re.split(r"[\s,]+", vb.group(1).strip()))
    kopf = re.search(r"<svg\b([^>]*)>", svg, re.S)
    erben = " ".join(f'{k}="{v}"' for k, v in re.findall(r'\b(fill|stroke|stroke-width|stroke-linecap|stroke-linejoin|fill-rule)\s*=\s*["\']([^"\']*)', kopf.group(1)))
    innen = svg[kopf.end():svg.rindex("</svg>")]
    return f"<g {erben}>{innen}</g>", x, y, b, h


_n = 0


def setz(t, x, y, breite=None, hoehe=None):
    """Baustein mit linker oberer Ecke x,y auf Breite oder Höhe skaliert; gibt (svg, breite, hoehe). IDs werden eindeutig."""
    global _n
    innen, vx, vy, b, h = t
    f = breite / b if breite else hoehe / h
    _n += 1
    for i in set(re.findall(r'\bid="([^"]+)"', innen)):
        innen = innen.replace(f'id="{i}"', f'id="{i}_{_n}"').replace(f"url(#{i})", f"url(#{i}_{_n})").replace(f'"#{i}"', f'"#{i}_{_n}"')
    return f'<g transform="translate({x:.3f} {y:.3f}) scale({f:.5f}) translate({-vx} {-vy})">{innen}</g>', b * f, h * f


def schreib(schrift, text, farbe, laufweite=0):
    from wortzeichen import setzen
    svg, info = setzen(str(schrift), text, None, laufweite, None, farbe)
    vb = info["viewBox"]
    # Rahmen auf Versalhöhe bis Grundlinie, damit Zeilen mit und ohne Unterlängen gleich sitzen
    t = teil(svg)
    return (t[0], vb[0], -info["versalhoehe"], vb[2], info["versalhoehe"])


def huelle(inhalt, x, y, b, h, mm=False):
    m = f' width="{b:g}mm" height="{h:g}mm"' if mm else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{x:g} {y:g} {b:g} {h:g}"{m}>{inhalt}</svg>\n'


def png(svg, breite=None, hoehe=None, grund=None):
    import cairosvg
    from PIL import Image
    d = cairosvg.svg2png(bytestring=svg.encode(), output_width=breite and round(breite), output_height=hoehe and round(hoehe), background_color=grund)
    return Image.open(io.BytesIO(d)).convert("RGBA")


def helligkeit(h):
    r, g, b = (int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return .2126 * lin(r) + .7152 * lin(g) + .0722 * lin(b)


def kontrast(a, b):
    x, y = sorted((helligkeit(a), helligkeit(b)))
    return (y + .05) / (x + .05)


class Marke:
    def __init__(s, pfad):
        s.ort = Path(pfad).resolve().parent
        s.d = json.loads(Path(pfad).read_text(encoding="utf-8"))
        s.f = {"dunkel": "#1b1b1b", "hell": "#ffffff", "akzent": "#1b1b1b", **s.d.get("farben", {})}
        s.text = s.d.get("schreibweise") or s.d["name"]
        s.schrift2 = s.p(s.d.get("schrift2") or s.d["schrift"])

    def p(s, rel):
        q = s.ort / rel
        if not q.exists():
            sys.exit(f"Datei fehlt: {q}")
        return q

    def farbe(s, w):
        return s.f.get(w, w)

    def zeichen(s, einfarbig=None, datei=None):
        from exportieren import umfaerben
        roh = s.p(datei or s.d["zeichen"]).read_text(encoding="utf-8")
        return teil(umfaerben(roh, einfarbig) if einfarbig else roh)

    def logo(s, art="quer", grund="hell", einfarbig=None, zeichen=None, schrift=None, umbruch=False, mit_zeile=True):
        """Zeichen + Name als ein Baustein. Abstände aus der Versalhöhe, das Zeichen optisch über der Schrift."""
        auf_dunkel = kontrast(s.farbe(grund), s.f["dunkel"]) < kontrast(s.farbe(grund), s.f["hell"])
        tinte = einfarbig or (s.f["hell"] if auf_dunkel else s.f["dunkel"])
        if zeichen is None:
            zeichen = s.zeichen(einfarbig) if einfarbig or not auf_dunkel else (s.zeichen(datei=s.d["zeichen_negativ"]) if s.d.get("zeichen_negativ") else s.zeichen(s.f["hell"]))
        schrift = schrift or s.p(s.d["schrift"])
        worte = s.text.replace(" ", "\n").split("\n") if umbruch else s.text.split("\n")
        namen = [schreib(schrift, w, tinte, s.d.get("laufweite", 0)) for w in worte]
        zeile = s.d.get("zeile") if mit_zeile else None      # Logo-Dateien ohne Zeile: sie verschwindet klein
        V, teile = 100, []
        namen_b = [n[3] * V / n[4] for n in namen]
        block_b, block_h = max(namen_b), V + (len(namen) - 1) * V * 1.42
        z = schreib(s.schrift2, zeile, tinte, 30) if zeile else None
        z_h = 0
        if z:
            zv = min(V * .36, V * .36 * block_b / (z[3] * V * .36 / z[4]))      # höchstens so breit wie der Name
            z_h = zv + V * .52
        if art == "quer":
            zh = max(V * 1.9, (block_h + z_h) * 1.12)
            zs, zb, _ = setz(zeichen, 0, 0, hoehe=zh)
            x, y = zb + V * .55, (zh - block_h - z_h) / 2
            teile.append(zs)
            for i, n in enumerate(namen):
                teile.append(setz(n, x, y + i * V * 1.42, hoehe=V)[0])
            if z:
                teile.append(setz(z, x + 2, y + block_h + V * .52, hoehe=zv)[0])
            return "".join(teile), 0, 0, x + block_b, zh
        zh = V * (3.1 + (len(namen) - 1) * 1.2)
        zb = zeichen[3] * zh / zeichen[4]
        if zb > max(block_b, V * 5) * .95:
            zh *= max(block_b, V * 5) * .95 / zb
            zb = zeichen[3] * zh / zeichen[4]
        B = max(block_b, zb)
        teile.append(setz(zeichen, (B - zb) / 2, 0, hoehe=zh)[0])
        y = zh + V * .62
        for i, n in enumerate(namen):
            teile.append(setz(n, (B - namen_b[i]) / 2, y + i * V * 1.42, hoehe=V)[0])
        if z:
            b_z = z[3] * zv / z[4]
            teile.append(setz(z, (B - b_z) / 2, y + block_h + V * .52, hoehe=zv)[0])
        return "".join(teile), 0, 0, B, y + block_h + z_h


def rand(t, anteil=.0):
    i, x, y, b, h = t
    r = anteil * max(b, h) + (h * .03)      # Unterlängen und runde Formen nicht abschneiden
    return huelle(i, round(x - r, 2), round(y - r, 2), round(b + 2 * r, 2), round(h + 2 * r, 2))


# ---------- blatt
def blatt(m):
    from PIL import Image, ImageDraw, ImageFont
    e = m.d["entwuerfe"]
    B, H = 620, 1010
    b = Image.new("RGB", (B * len(e), H), "white")
    z = ImageDraw.Draw(b)
    klein = ImageFont.load_default(19)

    def dazu(bild, x, y):
        b.paste(bild, (round(x), round(y)), bild)

    def pass_(svg, bb, hh, **k):
        t = png(svg, breite=bb * 2)
        t.thumbnail((bb, hh))
        return t
    for i, x in enumerate(e):
        x0 = i * B
        zc = m.zeichen(datei=x["svg"])
        roh = rand(zc)
        g = pass_(roh, 380, 380)
        dazu(g, x0 + (B - g.width) / 2, 60 + (380 - g.height) / 2)
        z.text((x0 + 20, 16), f"{'ABCDEF'[i]}  {x.get('titel', '')}"[:58], fill="black", font=klein)
        l = pass_(rand(m.logo("quer", zeichen=zc, schrift=m.p(x["schrift"]) if x.get("schrift") else None)), B - 90, 170)
        dazu(l, x0 + (B - l.width) / 2, 480 + (170 - l.height) / 2)
        xx = x0 + 60
        for px in (64, 32, 16):
            t = png(roh, hoehe=px)
            dazu(t, xx, 700 + 64 - px)
            xx += t.width + 34
        t = png(roh, hoehe=16)
        t = t.resize((t.width * 6, 96), Image.NEAREST)
        dazu(t, xx + 20, 680)
        z.rectangle((x0 + 30, 810, x0 + B - 30, 980), fill=m.f["dunkel"])
        n = pass_(rand(m.logo("quer", grund="dunkel", zeichen=m.zeichen(m.f["hell"], x["svg"]), schrift=m.p(x["schrift"]) if x.get("schrift") else None)), B - 130, 120)
        dazu(n, x0 + (B - n.width) / 2, 810 + (170 - n.height) / 2)
    ziel = m.ort / "arbeit/richtungen/blatt.jpg"
    ziel.parent.mkdir(parents=True, exist_ok=True)
    b.save(ziel, quality=88)
    print(ziel)


# ---------- Anwendungen (mm)
def zeilen(m, liste, farbe, x, y, versal, abstand=2.05, mitte=False, fett_erste=True):
    aus = []
    for i, t in enumerate(liste):
        w = schreib(m.p(m.d["schrift"]) if i == 0 and fett_erste else m.schrift2, t, farbe, 8)
        v = versal * (1.25 if i == 0 and fett_erste else 1)
        b = w[3] * v / w[4]
        aus.append(setz(w, x - b / 2 if mitte else x, y, hoehe=v)[0])
        y += v * abstand
    return "".join(aus), y


def flaeche(m, grund, b, h, r=3):
    return f'<rect x="{-r}" y="{-r}" width="{b + 2 * r}" height="{h + 2 * r}" fill="{m.farbe(grund)}"/>'


def eingepasst(t, x, y, b, h):
    f = min(b / t[3], h / t[4])
    return setz(t, x + (b - t[3] * f) / 2, y + (h - t[4] * f) / 2, breite=t[3] * f)[0]


def druckbild(m, a):
    """→ [(name, inhalt, breite, hoehe, form)]"""
    art, grund = a["art"], a.get("grund", "hell")
    gegen = m.f["hell"] if kontrast(m.farbe(grund), m.f["hell"]) > kontrast(m.farbe(grund), m.f["dunkel"]) else m.f["dunkel"]
    if art == "karte":
        b, h = a.get("mass", [85, 55])
        vorn = flaeche(m, grund, b, h) + eingepasst(m.logo(m.d.get("anordnung", "quer"), grund), b * .14, h * .2, b * .72, h * .6)
        g2 = a.get("grund_hinten", "hell" if grund != "hell" else "dunkel")
        t2 = m.f["hell"] if kontrast(m.farbe(g2), m.f["hell"]) > kontrast(m.farbe(g2), m.f["dunkel"]) else m.f["dunkel"]
        liste = a.get("zeilen", ["[Vorname Name]", "[Telefon]", "[E-Mail]", "[Adresse]"])
        hoch = 2.05 * 2.05 * (len(liste) + .25)
        zc = m.zeichen(t2) if g2 != "hell" else m.zeichen()
        hinten = flaeche(m, g2, b, h) + zeilen(m, liste, t2, 7, h - 6.2 - hoch + 2, 2.05)[0] + setz(zc, b - 7 - zc[3] * 15 / zc[4], 7, hoehe=15)[0]
        return [("karte-vorn", vorn, b, h, "eckig"), ("karte-hinten", hinten, b, h, "eckig")]
    if art == "schild":
        b, h = a["mass"]
        anord = a.get("anordnung", "quer" if b / h > 1.5 else "gestapelt")
        return [(a.get("name", "schild"), flaeche(m, grund, b, h) + eingepasst(m.logo(anord, grund), b * .07, h * .17, b * .86, h * .66), b, h, "eckig")]
    if art == "etikett":
        b, h = a["mass"]
        rund = a.get("form", "rund") == "rund"
        liste = a.get("zeilen", [])
        v = min(b, h) * .036
        if rund:
            grd = f'<circle cx="{b/2}" cy="{h/2}" r="{b/2+3}" fill="{m.farbe(grund)}"/><circle cx="{b/2}" cy="{h/2}" r="{b*.462}" fill="none" stroke="{gegen}" stroke-width="{b*.007:.2f}"/>'
        else:
            grd = flaeche(m, grund, b, h) + f'<rect x="{b*.035}" y="{b*.035}" width="{b*.93}" height="{h-b*.07}" fill="none" stroke="{gegen}" stroke-width="{b*.006:.2f}"/>'
        hz = v * 1.25 * 2.05 + max(0, len(liste) - 1) * v * 2.05 if liste else 0
        oben, seite = (.14, .19) if rund else (.1, .1)
        lh = h * (1 - 2 * oben) - hz
        i = grd + eingepasst(m.logo("gestapelt", grund, umbruch=a.get("umbruch", len(m.text) > 11)), b * seite, h * oben, b * (1 - 2 * seite), lh * .95)
        return [(a.get("name", "etikett"), i + zeilen(m, liste, gegen, b / 2, h * oben + lh + v * .6, v, mitte=True)[0], b, h, "rund" if rund else "eckig")]
    if art == "eigen":
        t = teil(m.p(a["svg"]).read_text(encoding="utf-8"))
        b, h = a["mass"]
        # Datei mit Beschnitt (aus marke/druck) oder ohne: am Seitenverhältnis erkennen
        mit = abs(t[3] / t[4] - (b + 6) / (h + 6)) < abs(t[3] / t[4] - b / h) - 1e-6
        return [(a.get("name", "eigen"), setz(t, -3 if mit else 0, -3 if mit else 0, breite=b + 6 if mit else b)[0], b, h, a.get("form", "eckig"))]
    sys.exit(f"Unbekannte Anwendung: {art}")


# ---------- Auf echtes Foto setzen: Perspektive, Licht der Wand, Kante, Schatten
def einsetzen(foto, bild, ecken, dicke=0, schatten=.5, lichtquelle=None):
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    F = np.asarray(foto.convert("RGB"), np.float32) / 255
    H, B = F.shape[:2]
    E = np.array(ecken, float)
    lang = max(np.hypot(*(E[1] - E[0])), np.hypot(*(E[3] - E[0])))
    bild = bild.copy()
    bild.thumbnail((lang * 1.6, lang * 1.6), Image.LANCZOS)

    def warp(b, ziel):
        w, h = b.size
        durchsichtig = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))          # durchsichtiger Rand: glatte statt treppiger Kanten
        durchsichtig.paste(b, (2, 2))
        b = durchsichtig
        A, r = [], []
        for (x, y), (u, v) in zip(ziel, ((2, 2), (w + 2, 2), (w + 2, h + 2), (2, h + 2))):
            A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
            r += [u, v]
        k = np.linalg.solve(np.array(A, float), np.array(r, float))
        rgba = np.asarray(b, np.float32) / 255
        vor = Image.fromarray((np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3:]]) * 255).astype("uint8"), "RGBA")
        t = np.asarray(vor.transform((B, H), Image.PERSPECTIVE, tuple(k), Image.BICUBIC), np.float32) / 255
        return t[..., :3], t[..., 3:]
    farbe, deck = warp(bild, E)
    L = np.asarray(lichtquelle.convert("RGB"), np.float32) / 255 if lichtquelle else F      # Licht vom Grund, nicht von der Karte darunter
    grau = L @ np.array([.299, .587, .114], np.float32)
    weich = gaussian_filter(grau, max(6, lang * .16))
    innen = deck[..., 0] > .5
    mittel = float(weich[innen].mean()) if innen.any() else .5
    licht = np.clip((weich / max(mittel, .05)), .6, 1.35)[..., None]          # Lichtverlauf der Wand
    raum = np.clip(.66 + .55 * mittel, .6, 1.03)                                # im dunklen Raum ist auch ein Schild dunkler
    ton = np.array([L[..., c][innen].mean() for c in range(3)]) if innen.any() else np.ones(3) * .5
    ton = 1 + .22 * (ton / max(ton.mean(), .05) - 1)                             # etwas Lichtfarbe
    korn = (grau - gaussian_filter(grau, 1.6))[..., None] * .12
    s = gaussian_filter(np.roll(deck[..., 0], (int(dicke * .9 + lang * .012), int(dicke * .35 + lang * .005)), (0, 1)), max(2, lang * .012 + dicke * .4))
    eng = gaussian_filter(np.roll(deck[..., 0], (int(dicke * .5) + 2, 1), (0, 1)), max(1.2, dicke * .25))
    F = F * (1 - schatten * np.clip(s, 0, 1)[..., None] * .8) * (1 - .45 * np.clip(eng, 0, 1)[..., None])
    if dicke:                                                                  # sichtbare Unterkante
        kante = np.zeros_like(deck)
        for i in range(1, int(dicke) + 1):
            kante = np.maximum(kante, np.roll(deck, (i, int(i * .3)), (0, 1)))
        kf = np.array([farbe[..., c][innen].mean() for c in range(3)]) * .42
        F = F * (1 - kante) + kf * licht * raum * kante
    F = F * (1 - deck) + np.clip(farbe * licht * raum * ton + korn * deck, 0, 1) * deck
    return Image.fromarray((np.clip(F, 0, 1) * 255).astype("uint8"))


def karton(bild, form, px):
    """Druckbild als liegendes Stück Papier: Form ausgeschnitten, leichte Papierstruktur."""
    import numpy as np
    from PIL import Image, ImageDraw
    B = bild.resize((px, round(px * bild.height / bild.width)), Image.LANCZOS).convert("RGBA")
    r = np.random.default_rng(3).normal(0, 2.2, (B.height, B.width, 1))
    a = np.asarray(B, np.float32)
    a[..., :3] = np.clip(a[..., :3] + r, 0, 255)
    B = Image.fromarray(a.astype("uint8"), "RGBA")
    maske = Image.new("L", (B.width * 2, B.height * 2), 0)
    d = ImageDraw.Draw(maske)
    (d.ellipse if form == "rund" else lambda k, fill: d.rounded_rectangle(k, B.width * .012, fill=fill))((0, 0, B.width * 2 - 1, B.height * 2 - 1), fill=255)
    B.putalpha(maske.resize(B.size, Image.LANCZOS))
    return B


def drehen(punkte, grad):
    import math
    c, s = math.cos(math.radians(grad)), math.sin(math.radians(grad))
    mx, my = sum(p[0] for p in punkte) / 4, sum(p[1] for p in punkte) / 4
    return [[mx + (x - mx) * c - (y - my) * s, my + (x - mx) * s + (y - my) * c] for x, y in punkte]


def paket(m):
    from PIL import Image, ImageDraw, ImageOps
    import cairosvg
    from exportieren import umfaerben
    a_logo, druck, bilder = m.ort / "arbeit/routen/a/logo", m.ort / "marke/druck", m.ort / "marke/bilder"
    for o in (a_logo, druck, bilder):
        o.mkdir(parents=True, exist_ok=True)
    haupt = m.d.get("anordnung", "quer")
    fassungen = {"zeichen": rand(m.zeichen()), "quer": rand(m.logo("quer", mit_zeile=False)), "gestapelt": rand(m.logo("gestapelt", mit_zeile=False))}
    if m.d.get("klein"):
        fassungen["klein"] = rand(m.zeichen(datei=m.d["klein"]))
    for k, v in fassungen.items():
        (a_logo / f"logo-{k}.svg").write_text(v, encoding="utf-8")
    # Bilder für den Blindtest: neutral benannt, nur Zeichen und Name
    blind = m.ort / "arbeit/blindtest/bilder"
    blind.mkdir(parents=True, exist_ok=True)
    for n, v in (("1", fassungen["zeichen"]), ("2", rand(schreib(m.p(m.d["schrift"]), m.text.replace("\n", " "), m.f["dunkel"], m.d.get("laufweite", 0))))):
        for px in (256, 64):
            png(v, hoehe=px if n == "1" else px / 3, grund="white").convert("RGB").save(blind / f"{n}{'' if px == 256 else '-klein'}.png")
    pruefung = subprocess.Popen([sys.executable, str(HIER / "logo_pruefen.py"), str(a_logo)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    # Logo-Satz mit dem vorhandenen Exporteur (PDF, EPS, PNG, Favicon), im Hintergrund; ohne Inkscape nimmt er cairosvg
    export = subprocess.Popen([sys.executable, str(HIER / "exportieren.py"), str(a_logo), str(m.ort / "marke"), "--grund", m.f["hell"], "--schwarz", "#1d1d1b"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    stuecke, szenen = [], []

    def drucke(s):
        name, inhalt, b, h, form = s
        # Schildmaße sind groß: PDF in Endmaß, das PNG für die Vorschau in fester Breite
        mit = huelle(inhalt, -3, -3, b + 6, h + 6, mm=True)
        (druck / f"{name}.svg").write_text(mit, encoding="utf-8")
        cairosvg.svg2pdf(bytestring=mit.encode(), write_to=str(druck / f"{name}.pdf"))
        t = png(huelle(inhalt, 0, 0, b, h), breite=1800 if b >= h else 1800 * b / h)
        return name, t, b, h, form
    for a in m.d.get("anwendungen", []):
        fertig = [drucke(s) for s in druckbild(m, a)]
        stuecke += fertig
        if a.get("foto") and a.get("ecken"):
            foto = Image.open(m.p(a["foto"])).convert("RGB")
            name, t, b, h, form = fertig[0]
            k = karton(t, form, t.width) if form == "rund" else t
            szene = einsetzen(foto, k, a["ecken"], a.get("dicke", 0), a.get("schatten", .5))
        else:                      # liegt auf Material oder ruhigem Grund, von oben gesehen
            B, H = 1600, 1066
            foto = ImageOps.fit(Image.open(m.p(a["auf"])).convert("RGB"), (B, H)) if a.get("auf") else Image.new("RGB", (B, H), m.farbe(a.get("unterlage", "#cfc8ba")))
            szene = foto
            n = len(fertig)
            for i, (name, t, b, h, form) in enumerate(fertig):
                w = min(B * (.5 if n > 1 else .62), H * (.62 if n > 1 else .74) * b / h)
                hh = w * h / b
                cx, cy = (B * (.34 + .34 * i), H * (.37 + .27 * i)) if n > 1 else (B / 2, H / 2)
                q = drehen([[cx - w / 2, cy - hh / 2], [cx + w / 2, cy - hh / 2], [cx + w / 2, cy + hh / 2], [cx - w / 2, cy + hh / 2]], a.get("dreh", -5 if n > 1 else -3))
                szene = einsetzen(szene, karton(t, form, 1400), q, 0, .55, foto)
        name = a.get("name", a["art"])
        szene.save(bilder / f"{name}.jpg", quality=90)
        szenen.append((name, szene))
    # Übersicht: Logo groß auf Hell und Dunkel, klein, dann die Anwendungen
    B, R = 2400, 40
    ob = Image.new("RGB", (B, 760), m.f["hell"])
    d = ImageDraw.Draw(ob)

    def rein(bild, x, y, b, h):
        bild.thumbnail((b, h), Image.LANCZOS)
        ob.paste(bild, (round(x + (b - bild.width) / 2), round(y + (h - bild.height) / 2)), bild)
    rein(png(rand(m.logo(haupt)), breite=2400), 110, 110, 1180, 540)
    d.rectangle((1400, 0, B, 460), fill=m.f["dunkel"])
    rein(png(rand(m.logo("quer" if haupt != "quer" else "gestapelt", "dunkel")), breite=1600), 1500, 70, 800, 320)
    x = 1480
    for px in (128, 64, 32, 16):
        t = png(fassungen["klein" if px <= 32 and "klein" in fassungen else "zeichen"], hoehe=px)
        ob.paste(t, (x, 610 + 64 - px), t)
        x += t.width + 44
    s = png(umfaerben(fassungen["zeichen"], "#1d1d1b"), hoehe=150)
    ob.paste(s, (B - 100 - s.width, 536), s)
    reihen, rest = [], list(szenen)
    while rest:
        n = 1 if len(rest) == 1 or (len(rest) == 3 and not reihen) else 2
        gruppe, rest = rest[:n], rest[n:]
        h = min(1100, (B - R * (n - 1)) / sum(b.width / b.height for _, b in gruppe))
        reihe = Image.new("RGB", (B, round(h)), "white")
        bb = (B - R * (n - 1)) / n if n == 1 else None
        x = 0
        for _, b in gruppe:
            w = round(bb or h * b.width / b.height)
            reihe.paste(ImageOps.fit(b, (w, round(h)), Image.LANCZOS), (round(x), 0))
            x += w + R
        reihen.append(reihe)
    ganz = Image.new("RGB", (B, 760 + sum(r.height + R for r in reihen)), "white")
    ganz.paste(ob, (0, 0))
    y = 760 + R
    for r in reihen:
        ganz.paste(r, (0, y))
        y += r.height + R
    ganz.save(m.ort / "marke/uebersicht.png")
    aus = export.communicate()[0]
    if export.returncode:
        print("Logo-Satz unvollständig:", aus.strip()[-300:])
    for z in pruefung.communicate()[0].splitlines():
        if re.match(r"\s*(P0|P1)\b", z):
            print("Logo-Prüfung:", z.strip().replace(str(m.ort) + "/", ""))
    for n, w in (("Name auf hell", kontrast(m.f["dunkel"], m.f["hell"])), ("Akzent auf hell", kontrast(m.f["akzent"], m.f["hell"]))):
        print(f"Kontrast {n}: {w:.1f}{'' if w >= (4.5 if 'Name' in n else 3) else ' – ZU WENIG'}")
    print(f"{m.ort / 'marke/uebersicht.png'} · Druck: {', '.join(s[0] for s in stuecke) or 'keine'} · Logos in {m.ort / 'marke/logo'}")
    return export.returncode or pruefung.returncode


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("blatt", "paket"):
        sys.exit(__doc__)
    bereit()
    sys.exit({"blatt": blatt, "paket": paket}[sys.argv[1]](Marke(sys.argv[2])))
