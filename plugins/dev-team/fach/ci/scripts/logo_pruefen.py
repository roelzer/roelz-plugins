#!/usr/bin/env python3
"""Logo-Prüfung des CI-Bauers, ohne KI (Regeln P1, P2, P4, P8 aus plan.md; mit --paket P5 und P7).

Aufruf:
  python3 logo_pruefen.py <datei.svg | ordner> [--art auto|zeichen|wort] [--palette farben.json]
                          [--beschreibung routen.md] [--json ziel.json] [--blatt ziel.png]
  python3 logo_pruefen.py --paket ci/<name>/marke [--json ziel.json]

Was geprüft wird (je SVG):
  P1  klein erkennbar: bei 16 px (Bildzeichen) bzw. 24 px Höhe (Wortzeichen) gerendert und morphologisch
      geöffnet (Kern = halbe Zielpixelbreite). Bleibt zu wenig Fläche, sind Linien zu dünn. Teile, die ganz
      verschwinden (Tagline, Punkte), werden einzeln gemeldet. Zwischenräume, die zulaufen, als Hinweis.
  P2  einfarbig und negativ: Formen, die sich nur durch Farbe trennen, verschmelzen in der Silhouette;
      weiße Flächen als Ersatz für Aussparungen verschwinden im Negativ.
  P4  SVG sauber: viewBox, kein <image>/<text>/<filter>/<foreignObject>/<script>, keine fremden Server,
      kein Verlauf im Zeichen, keine Haarlinien, Farben aus der Palette, Dateigröße.
  P4  (Hinweis, Schwere P2) Geometrie bei 800 %: Kanten kürzer als 1 % der Zeichenbreite (Kerben, Splitter)
      und Ecken, die fast, aber nicht ganz fluchten (Versatz unter 1 Einheit, z. B. H59.5 neben H60) – Training c1/c2.
  P8  Klischee-Stichwort in Dateiname, Titel, IDs oder Beschreibung → Begründung Pflicht.
  P8  (P0, nicht begründbar) Verwechslungsfalle aus wissen/klischees.md, maschinell erkannt: Dreieck im Quadrat
      (quadratische Silhouette mit dreieckiger Aussparung; Kritik Runde 2: „trotz eigener Regel im Quadrat“).
  P11 Wort lesbar: Wortzeichen gerendert und per OCR (tesseract) gelesen; liest es den Namen nicht, P1
      (Kritik Runde 2: „ho▮zmann“). Name aus --name, sonst aus route.json neben logo/ (wortzeichen, sonst firma).

Ergebnis: JSON (ok = kein P0) und ein Prüfbild (16/32/64 px, vergrößert, einfarbig, negativ) für den Kritiker.
Standardziel, wenn die Datei unter ci/<name>/ liegt: ci/<name>/arbeit/pruefung/logo-<kurz>.json und .png.
Braucht numpy und Pillow; rendert mit cairosvg (pip install cairosvg) oder, wenn das fehlt, mit Inkscape.
Exit 0 = kein P0, 1 = P0 gefunden, 2 = Aufruf falsch oder Werkzeug fehlt.
"""

import argparse
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    print("numpy und Pillow fehlen: pip install numpy pillow", file=sys.stderr)
    sys.exit(2)

# Schwellen (Eichung: tests/test_logo_pruefen.py mit tests/beispiele/gut und schlecht)
P1_ZEICHEN = 0.85      # Flächenerhalt Bildzeichen bei 16 px
P1_WORT = 0.70         # Flächenerhalt Wortzeichen bei 24 px Höhe
RASTER = 32            # Render-Pixel je Zielpixel
HAARLINIE = 0.5        # Strichstärke unter einem halben Zielpixel = Haarlinie
MAX_KB = 15
KLISCHEES = {
    "glühbirne": "Glühbirne", "gluehbirne": "Glühbirne", "bulb": "Glühbirne", "zahnrad": "Zahnrad", "gear": "Zahnrad",
    "cog": "Zahnrad", "globus": "Globus", "weltkugel": "Globus", "globe": "Globus", "swoosh": "Swoosh",
    "haekchen": "Häkchen", "häkchen": "Häkchen", "check": "Häkchen", "blatt": "Blatt", "leaf": "Blatt",
    "haus": "Haus mit Dach", "house": "Haus mit Dach", "dach": "Haus mit Dach", "roof": "Haus mit Dach",
    "puzzle": "Puzzleteil", "glocke": "Glocke", "herz": "Herz", "heart": "Herz", "hand": "Hände",
    "haende": "Hände", "hände": "Hände", "handshake": "Handschlag", "handschlag": "Handschlag",
    "schaltkreis": "Schaltkreis", "circuit": "Schaltkreis", "chip": "Schaltkreis", "kreuz": "Kreuz", "cross": "Kreuz",
    "schild": "Schutzschild", "shield": "Schutzschild", "pfeil": "Pfeil nach oben", "arrow": "Pfeil",
    "balken": "Balkendiagramm", "chart": "Balkendiagramm", "sprechblase": "Sprechblase", "bubble": "Sprechblase",
    "strichmann": "Strichmännchen", "figur": "Strichmännchen", "person": "Strichmännchen", "infinity": "Unendlich",
    "unendlich": "Unendlich", "hobel": "Hobel", "saege": "Säge", "säge": "Säge", "baum": "Baum", "tree": "Baum",
    "welle": "Welle", "wave": "Welle", "sonne": "Sonne", "sun": "Sonne", "flamme": "Flamme", "flame": "Flamme",
    "tropfen": "Tropfen", "drop": "Tropfen", "zahn": "Zahn", "tooth": "Zahn", "monogramm-kreis": "Initialen im Kreis",
    "ordner": "Ordner-Icon", "folder": "Ordner-Icon", "wolke": "Wolke", "cloud": "Wolke", "cursor": "Cursor",
    "warndreieck": "Warndreieck",
}
# Mehrdeutige Stichworte (Kritik Runde 4: „blatt“ erzwang Zeilen „Klischee: Blatt – Wendung: Papier“ für Aufmaßblätter).
# Steht in derselben Zeile ein Wort aus dem Kontext, ist die andere Bedeutung gemeint → kein P8.
MEHRDEUTIG = {
    "blatt": r"papier|aufma(ß|ss)|zeichnung|zeichenblatt|skizze|formular|lieferschein|din|a4|a3|seite|notiz|druck|bogen|"
             r"plan|schriftfeld|blätter|sägeblatt|tischblatt|türblatt|furnier",
    "welle": r"wellpappe|welle des|antrieb|maschine",
    "schild": r"ladenschild|wandschild|türschild|firmenschild|schild am|straßenschild|strassenschild",
    "balken": r"holzbalken|dachbalken|deckenbalken|querbalken|maßlinie|masslinie",
    "kreuz": r"kreuzung|überkreuz|ueberkreuz|kreuzverbindung|kreuzfuge|kreuzstoß|kreuzstoss",
    "hand": r"handwerk|handlauf|handarbeit|hand gezeichnet|von hand|handschrift",
}
ERLAUBTE_FARBEN_IMMER = {"none", "transparent", "currentcolor", "inherit"}

SVG = "{http://www.w3.org/2000/svg}"


def befund(regel, schwere, text, **mehr):
    d = {"regel": regel, "schwere": schwere, "text": text}
    d.update(mehr)
    return d


# ---------------------------------------------------------------- Rendern

def render(svg_bytes, breite, hoehe):
    """SVG → RGBA-Array (hoehe × breite × 4, uint8)."""
    try:
        import cairosvg  # noqa: WPS433
        png = cairosvg.svg2png(bytestring=svg_bytes, output_width=breite, output_height=hoehe)
        return np.array(Image.open(io.BytesIO(png)).convert("RGBA"))
    except ImportError:
        pass
    ink = shutil.which("inkscape")
    if not ink:
        print("Weder cairosvg noch Inkscape gefunden: pip install cairosvg  oder  apt-get install -y inkscape", file=sys.stderr)
        sys.exit(2)
    with tempfile.TemporaryDirectory() as d:
        ein, aus = os.path.join(d, "a.svg"), os.path.join(d, "a.png")
        open(ein, "wb").write(svg_bytes)
        subprocess.run([ink, ein, "--export-type=png", "--export-filename=" + aus, "-w", str(breite), "-h", str(hoehe)],
                       capture_output=True, check=False)
        return np.array(Image.open(aus).convert("RGBA"))


def masse(wurzel):
    vb = wurzel.get("viewBox")
    if vb:
        z = [float(x) for x in re.split(r"[\s,]+", vb.strip()) if x]
        if len(z) == 4 and z[2] > 0 and z[3] > 0:
            return z[2], z[3]
    try:
        return float(re.sub(r"[a-z%]+$", "", wurzel.get("width", ""))), float(re.sub(r"[a-z%]+$", "", wurzel.get("height", "")))
    except ValueError:
        return None


# ---------------------------------------------------------------- Bildverarbeitung (numpy, scipy wenn vorhanden)

def _min_max_filter(a, k, fn):
    if k <= 1:
        return a.copy()
    pad = k // 2
    from numpy.lib.stride_tricks import sliding_window_view
    for achse in (0, 1):
        breit = [(0, 0), (0, 0)]
        breit[achse] = (pad, k - 1 - pad)
        p = np.pad(a, breit, constant_values=False)
        a = fn(sliding_window_view(p, k, axis=achse), axis=-1)
    return a


def oeffnen(maske, k):
    try:
        from scipy import ndimage
        return ndimage.binary_opening(maske, structure=np.ones((k, k), bool))
    except ImportError:
        return _min_max_filter(_min_max_filter(maske, k, np.min), k, np.max)


def schliessen(maske, k):
    p = k  # Rand, damit Schließen am Bildrand nichts abschneidet
    m = np.pad(maske, p, constant_values=False)
    try:
        from scipy import ndimage
        r = ndimage.binary_closing(m, structure=np.ones((k, k), bool))
    except ImportError:
        r = _min_max_filter(_min_max_filter(m, k, np.max), k, np.min)
    return r[p:-p, p:-p]


def beschriften(maske):
    """Zusammenhängende Flächen (8er-Nachbarschaft). Gibt (labels, anzahl) zurück."""
    try:
        from scipy import ndimage
        return ndimage.label(maske, structure=np.ones((3, 3), int))
    except ImportError:
        lab = np.zeros(maske.shape, int)
        n = 0
        h, w = maske.shape
        for y in range(h):
            for x in range(w):
                if maske[y, x] and not lab[y, x]:
                    n += 1
                    stapel = [(y, x)]
                    lab[y, x] = n
                    while stapel:
                        cy, cx = stapel.pop()
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                ny, nx = cy + dy, cx + dx
                                if 0 <= ny < h and 0 <= nx < w and maske[ny, nx] and not lab[ny, nx]:
                                    lab[ny, nx] = n
                                    stapel.append((ny, nx))
        return lab, n


# ---------------------------------------------------------------- Farben

FARBNAMEN = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000", "blue": "#0000ff",
             "gray": "#808080", "grey": "#808080", "yellow": "#ffff00", "orange": "#ffa500"}


def norm_farbe(w):
    w = (w or "").strip().lower()
    if not w or w in ERLAUBTE_FARBEN_IMMER or w.startswith("url("):
        return None
    if w in FARBNAMEN:
        return FARBNAMEN[w]
    m = re.fullmatch(r"#([0-9a-f]{3})", w)
    if m:
        return "#" + "".join(c * 2 for c in m.group(1))
    if re.fullmatch(r"#[0-9a-f]{6}", w):
        return w
    m = re.fullmatch(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", w)
    if m:
        return "#%02x%02x%02x" % tuple(int(x) for x in m.groups())
    return w


def farben_im_svg(text, verlauf=True):
    muster = r'(?:fill|stroke|stop-color)' if verlauf else r'(?:fill|stroke)'
    roh = re.findall(muster + r'\s*[=:]\s*["\']?\s*([^;"\'\s>)]+\)?)', text, re.I)
    return {f for f in (norm_farbe(r) for r in roh) if f}


def ist_weiss(hexwert):
    if not hexwert or not hexwert.startswith("#") or len(hexwert) != 7:
        return False
    r, g, b = (int(hexwert[i:i + 2], 16) for i in (1, 3, 5))
    return min(r, g, b) >= 245


# ---------------------------------------------------------------- Prüfungen

def art_raten(pfad, b, h):
    n = os.path.basename(pfad).lower()
    if re.search(r"zeichen|bildmarke|mark|icon|favicon|signet|emblem|stempel", n):
        return "zeichen"
    if re.search(r"wort|quer|logo|schriftzug|wordmark|gestapelt", n):
        return "wort"
    return "wort" if b / h > 2.2 else "zeichen"


def pruefe_svg_text(pfad, text, wurzel, art, palette):
    out = []
    groesse = masse(wurzel)
    if not wurzel.get("viewBox"):
        out.append(befund("P4", "P0", "kein viewBox – ohne viewBox skaliert das Logo nicht sauber"))
    for tag, grund in (("image", "eingebettetes Rasterbild – ein Logo ist reiner Vektor"),
                       ("text", "Text nicht in Pfade umgewandelt (Schrift fehlt beim Empfänger)"),
                       ("filter", "Filter (Schatten, Weichzeichner) gehören nicht ins Zeichen"),
                       ("foreignObject", "foreignObject (HTML im SVG) ist kein sauberer Vektor"),
                       ("script", "Skript im SVG")):
        if re.search(r"<\s*(svg:)?%s[\s>/]" % tag, text, re.I):
            out.append(befund("P4", "P0", grund))
    if re.search(r"\bfilter\s*[:=]\s*[\"']?url", text, re.I) and not any(b["text"].startswith("Filter") for b in out):
        out.append(befund("P4", "P0", "Filter (Schatten, Weichzeichner) gehören nicht ins Zeichen"))
    if re.search(r"<\s*(svg:)?(linear|radial)Gradient|<\s*(svg:)?mesh", text, re.I):
        out.append(befund("P4", "P0", "Verlauf im Zeichen – Hauptlogo trägt durch Form, nicht durch Verlauf (Verlauf höchstens in der Bildwelt)"))
    if re.search(r"(href|src)\s*=\s*[\"']\s*https?://|url\(\s*[\"']?https?://|@import", text, re.I):
        out.append(befund("P4", "P0", "lädt etwas von einem fremden Server"))
    if re.search(r"@font-face|font-family", text, re.I) and not re.search(r"<\s*text", text, re.I):
        out.append(befund("P4", "P1", "Schriftangabe im SVG ohne Text – Rest aus dem Zeichenprogramm, entfernen"))
    if re.search(r"opacity\s*[:=]\s*[\"']?0?\.\d", text, re.I):
        out.append(befund("P4", "P1", "Transparenz im Zeichen – druckt unsauber (Folie, Stick, Stempel)"))
    kb = len(text.encode("utf-8")) / 1024
    if kb > MAX_KB:
        out.append(befund("P4", "P1", "Datei %.0f KB (Ziel unter %d KB) – Pfade vereinfachen" % (kb, MAX_KB)))
    # Haarlinien: Strichstärke in Zielpixeln
    if groesse:
        b, h = groesse
        ziel = 16.0 / max(b, h) if art == "zeichen" else ziel_hoehe(art) / h
        for w in re.findall(r'stroke-width\s*[=:]\s*["\']?\s*([\d.]+)', text, re.I):
            px = float(w) * ziel
            if 0 < px < HAARLINIE:
                out.append(befund("P4", "P0", "Haarlinie: Strich %.2f px bei %s (unter %.1f px)" % (
                    px, "16 px" if art == "zeichen" else "%d px Höhe" % ziel_hoehe(art), HAARLINIE)))
                break
    farben = farben_im_svg(text)
    if palette:
        fremd = sorted(f for f in farben if f.startswith("#") and f not in palette and f not in ("#000000", "#ffffff"))
        if fremd:
            out.append(befund("P4", "P1", "Farben außerhalb der Palette: " + ", ".join(fremd)))
    weisse = [f for f in farben if ist_weiss(f)]
    andere = [f for f in farben if not ist_weiss(f)]
    if weisse and andere:
        out.append(befund("P2", "P0", "weiße Fläche als Ersatz für eine Aussparung – im Negativ und auf farbigem Grund verschwindet sie. Aussparung als Loch im Pfad (fill-rule/evenodd) bauen"))
    return out, farben, groesse


def ziel_hoehe(art):
    """Kleinste Höhe in Pixeln, in der die Fassung klar bleiben muss: Name unter dem Zeichen braucht die doppelte Höhe."""
    return 48.0 if art == "gestapelt" else 24.0


def pruefe_bild(svg_bytes, art, groesse, farben):
    """P1 und P2 per Rendern. Gibt (befunde, werte, bilder) zurück."""
    out, werte = [], {}
    b, h = groesse
    if art == "zeichen":
        s = RASTER * 16.0 / max(b, h)
        schwelle, ziel = P1_ZEICHEN, "16 px"
    else:
        s = RASTER * ziel_hoehe(art) / h
        schwelle, ziel = P1_WORT, "%d px Höhe" % ziel_hoehe(art)
    W, H = max(1, int(round(b * s))), max(1, int(round(h * s)))
    if W * H > 40_000_000:
        f = (40_000_000 / (W * H)) ** 0.5
        W, H = int(W * f), int(H * f)
    rgba = render(svg_bytes, W, H)
    tinte = rgba[..., 3] > 127
    flaeche = int(tinte.sum())
    if not flaeche:
        out.append(befund("P1", "P0", "Zeichen ist leer (nichts gerendert)"))
        return out, werte, {}
    k = RASTER // 2
    offen = oeffnen(tinte, k)
    erhalt = float(offen.sum()) / flaeche
    werte["flaechenerhalt"] = round(erhalt, 3)
    werte["ziel"] = ziel
    if erhalt < schwelle:
        out.append(befund("P1", "P0", "bei %s bleiben nur %.0f %% der Fläche (Ziel mindestens %.0f %%) – Linien oder Details zu fein"
                          % (ziel, erhalt * 100, schwelle * 100), wert=round(erhalt, 3)))
    # Teile, die verschwinden (Tagline, Punkte, feine Ornamente)
    lab, n = beschriften(tinte)
    weg_n, weg_f = 0, 0
    if n:
        groessen = np.bincount(lab.ravel(), minlength=n + 1)
        bleibt = np.bincount(lab.ravel(), weights=offen.ravel(), minlength=n + 1)
        rausch = max(4, int(0.0002 * W * H))
        for i in range(1, n + 1):
            if groessen[i] >= rausch and bleibt[i] / groessen[i] < 0.3:
                weg_n += 1
                weg_f += int(groessen[i])
    werte["teile"] = int(n)
    werte["teile_verschwinden"] = weg_n
    if weg_n and (weg_n >= 3 or weg_f / flaeche > 0.02):
        out.append(befund("P1", "P0", "%d Teile verschwinden bei %s ganz (Tagline, feine Schrift, Punkte?) – raus aus dem Zeichen oder größer" % (weg_n, ziel)))
    elif weg_n:
        out.append(befund("P1", "P1", "%d kleines Teil verschwindet bei %s" % (weg_n, ziel)))
    # Zwischenräume, die zulaufen
    zu = schliessen(tinte, k)
    zulauf = float((zu & ~tinte).sum()) / flaeche
    werte["zwischenraum_zulauf"] = round(zulauf, 3)
    if zulauf > 0.15:
        out.append(befund("P1", "P1", "Zwischenräume laufen bei %s zu (%.0f %% der Fläche) – Abstände größer" % (ziel, zulauf * 100)))
    # P2: Formen nur durch Farbe getrennt? Farbfassung mit 256 px gegen Silhouette
    s2 = 256.0 / max(b, h)
    w2, h2 = max(1, int(b * s2)), max(1, int(h * s2))
    klein = render(svg_bytes, w2, h2)
    a = klein[..., 3] > 127
    _, n_sil = beschriften(a)
    rgb = klein[..., :3].astype(int)
    farbliste = [f for f in farben if f.startswith("#") and len(f) == 7]
    n_farbig = 0
    if len(farbliste) >= 2:
        ref = np.array([[int(f[i:i + 2], 16) for i in (1, 3, 5)] for f in farbliste])
        abst = ((rgb[..., None, :] - ref[None, None, :, :]) ** 2).sum(-1)
        naechste = abst.argmin(-1)
        rausch = max(3, int(0.0005 * w2 * h2))
        for i in range(len(farbliste)):
            m = a & (naechste == i)
            lab2, n2 = beschriften(m)
            if n2:
                gr = np.bincount(lab2.ravel())[1:]
                n_farbig += int((gr >= rausch).sum())
        lab_s, _ = beschriften(a)
        gr_s = np.bincount(lab_s.ravel())[1:]
        n_sil = int((gr_s >= rausch).sum())
        werte["formen_farbig"] = n_farbig
        werte["formen_einfarbig"] = n_sil
        if n_sil < n_farbig:
            out.append(befund("P2", "P0", "einfarbig verschmelzen %d Formen zu %d – Teile trennen sich nur durch Farbe. Abstand (Luft) zwischen die Formen"
                              % (n_farbig, n_sil)))
    bilder = {"rgba": rgba, "tinte": tinte, "offen": offen}
    return out, werte, bilder


def route_abschnitt(pfad, beschreibung):
    """Liegt das Logo unter routen/<r>/ und hat routen.md Abschnitte „## Route <R> …“, zählt nur der eigene
    Abschnitt. Grund: Training c2 (30.11.2026) – „Schutzschild“ im Branchenstandard-Absatz und in Route C
    wurde allen drei Routen als Klischee angekreidet."""
    m = re.search(r"routen[\\/]([a-z])[\\/]", pfad.replace(os.sep, "/") + "/", re.I)
    if not m or not beschreibung:
        return beschreibung
    teile = re.split(r"(?m)^(?=##\s+Route\s+[A-Za-z]\b)", beschreibung)
    for t in teile:
        k = re.match(r"##\s+Route\s+([A-Za-z])\b", t)
        if k and k.group(1).lower() == m.group(1).lower():
            return t
    return beschreibung


def pruefe_klischee(pfad, text, beschreibung):
    quellen = [os.path.basename(pfad).lower()]
    quellen += [t.lower() for t in re.findall(r"<title>([^<]*)</title>|<desc>([^<]*)</desc>", text) for t in t if t]
    quellen += [i.lower() for i in re.findall(r'\bid\s*=\s*["\']([^"\']+)', text)]
    fund = set()
    for q in quellen:
        for wort in re.split(r"[^a-zäöüß]+", q):
            if wort in KLISCHEES:
                fund.add(KLISCHEES[wort])
    beschreibung = route_abschnitt(pfad, beschreibung)
    # nur Zeilen, die das Zeichen beschreiben („Ladenschild“ als Anwendung ist kein Klischee)
    besch = "\n".join(z for z in (beschreibung or "").lower().splitlines() if re.search(r"zeichen|idee|symbol|motiv", z)
                      and not re.match(r"\s*[-*]?\s*\**(szenen?|anwendung(en)?|mockups?|klischee)\b", z))   # Anwendungszeilen nicht
    besch = re.sub(r"`[^`]*`|\S+\.(svg|png|jpe?g|html|json|md)\b", " ", besch)                      # Dateinamen/Code nicht
    for wort, name in KLISCHEES.items():
        if len(wort) <= 3:
            continue
        for zeile in besch.splitlines():
            if re.search(r"\b%s\b" % re.escape(wort), zeile) and not (wort in MEHRDEUTIG and re.search(MEHRDEUTIG[wort], zeile)):
                fund.add(name)   # mehrdeutig: Kontext in derselben Zeile zeigt die andere Bedeutung („Blatt Papier“) → nicht
                break
    if not fund:
        return []
    begruendet = bool(re.search(r"klischee[^\n]{0,80}(begründung|wendung|bewusst)", (beschreibung or "").lower()))
    return [befund("P8", "P1", "Klischee-Stichwort (%s)%s" % (", ".join(sorted(fund)),
                   " – Begründung in routen.md vorhanden" if begruendet else
                   " – in routen.md begründen (Zeile „Klischee: … Wendung: …“) oder Idee wechseln"), begruendet=begruendet)]


# ---------------------------------------------------------------- Geometrie (Kerben, Versätze; Kritik c1/c2)

_PFAD_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_ANZAHL = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def pfad_teile(d):
    """SVG-Pfad → Liste von Teilpfaden, je Teilpfad Liste der Knoten (x, y, gerade_davor)."""
    teile, akt, x, y, sx, sy, cmd = [], [], 0.0, 0.0, 0.0, 0.0, None
    tok = _PFAD_TOKEN.findall(d or "")
    i = 0
    while i < len(tok):
        t = tok[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                if akt:
                    akt.append((sx, sy, True))
                    teile.append(akt)
                akt, x, y = [], sx, sy
                continue
        if cmd is None:
            break
        n = _ANZAHL[cmd.upper()]
        werte = [float(v) for v in tok[i:i + n]]
        if len(werte) < n:
            break
        i += n
        rel = cmd.islower()
        c = cmd.upper()
        if c == "M":
            if akt:
                teile.append(akt)
            x, y = (x + werte[0], y + werte[1]) if rel else (werte[0], werte[1])
            sx, sy, akt = x, y, [(x, y, True)]
            cmd = "l" if rel else "L"
            continue
        if c == "H":
            x = x + werte[0] if rel else werte[0]
        elif c == "V":
            y = y + werte[0] if rel else werte[0]
        else:
            x, y = (x + werte[-2], y + werte[-1]) if rel else (werte[-2], werte[-1])
        akt.append((x, y, c in "LHV"))
    if akt:
        teile.append(akt)
    return teile


def pruefe_geometrie(text, groesse, art="zeichen"):
    """Hinweise (P2) auf Kerben und Fast-Fluchten. Nur gerade Kanten zählen (Kurvenpunkte einer Schrift fluchten nie).
    Maßstab: beim Bildzeichen die Breite, beim Wortzeichen die Höhe (sonst wäre 1 % eines breiten Schriftzugs riesig)."""
    if not groesse:
        return []
    breite = groesse[1] if art in ("wort", "gestapelt") else max(groesse)
    kurz_grenze, kurz_min = 0.01 * breite, 0.0005 * breite
    vers_hoch, vers_tief = min(1.0, 0.015 * breite), max(0.1, 0.0015 * breite)
    kerben, ecken = [], []
    for d in re.findall(r'\sd\s*=\s*["\']([^"\']+)', text):
        for teil in pfad_teile(d):
            for (x0, y0, _), (x1, y1, gerade) in zip(teil, teil[1:]):
                laenge = math.hypot(x1 - x0, y1 - y0)
                if gerade and kurz_min < laenge < kurz_grenze:
                    kerben.append((round(x0, 2), round(y0, 2), round(laenge, 2)))
            n = len(teil)
            for k in range(1, n):
                # Ecke = Knoten zwischen zwei geraden Kanten
                if teil[k][2] and (k + 1 < n and teil[k + 1][2] or k + 1 == n):
                    ecken.append((teil[k][0], teil[k][1]))
    versatz = []
    for achse, name in ((0, "x"), (1, "y")):
        werte = sorted({round(e[achse], 3) for e in ecken})
        for a, b in zip(werte, werte[1:]):
            if vers_tief <= b - a < vers_hoch:
                versatz.append("%s %g/%g" % (name, a, b))
    out = []
    if kerben:
        out.append(befund("P4", "P2", "%d Kante(n) kürzer als 1 %% der Zeichenbreite (Kerbe, Splitter), z. B. bei %s – bei 800 %% ansehen, "
                          "mit pathops vereinigen" % (len(kerben), ", ".join("(%g, %g) Länge %g" % k for k in kerben[:3])), kerben=len(kerben)))
    if versatz:
        out.append(befund("P4", "P2", "%d Ecke(n) fluchten fast, aber nicht ganz (Versatz unter 1 Einheit): %s – auf eine Kante legen "
                          "oder deutlich absetzen" % (len(versatz), ", ".join(versatz[:4])), versatz=len(versatz)))
    return out


# ---------------------------------------------------------------- Verwechslungsfalle Dreieck im Quadrat (Kritik Runde 2)

KLISCHEE_REGEL_DREIECK = ("wissen/klischees.md: „Dreieck im Quadrat = Warndreieck/Gefahrstoff … Das Schreinerdreieck braucht "
                          "eine Form, die nicht auf der Spitze steht oder nicht im Quadrat sitzt.“")


def _huelle(punkte):
    """Konvexe Hülle (monotone chain) einer Punktliste [(x, y), …]."""
    punkte = sorted(set(punkte))
    if len(punkte) < 3:
        return punkte
    def kreuz(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    unten, oben = [], []
    for q in punkte:
        while len(unten) >= 2 and kreuz(unten[-2], unten[-1], q) <= 0:
            unten.pop()
        unten.append(q)
    for q in reversed(punkte):
        while len(oben) >= 2 and kreuz(oben[-2], oben[-1], q) <= 0:
            oben.pop()
        oben.append(q)
    return unten[:-1] + oben[:-1]


def _flaeche(poly):
    return abs(sum(poly[i][0] * poly[i - 1][1] - poly[i - 1][0] * poly[i][1] for i in range(len(poly)))) / 2


def dreieck_im_quadrat(svg_bytes, groesse):
    """Heuristik: Silhouette fast quadratisch und voll, darin eine helle Aussparung, deren Hülle ein Dreieck ist.
    Durchgehende Fugen (Spalten/Zeilen fast ganz hell) zählen nicht zur Aussparung. Gibt (treffer, werte) zurück."""
    b, h = groesse
    s = 160.0 / max(b, h)
    W, H = max(1, int(round(b * s))), max(1, int(round(h * s)))
    tinte = render(svg_bytes, W, H)[..., 3] > 127
    ys, xs = np.nonzero(tinte)
    if len(xs) < 50:
        return False, {}
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    bw, bh = x1 - x0, y1 - y0
    werte = {"seitenverhaeltnis": round(float(bw / bh), 2)}
    if not 0.8 <= bw / bh <= 1.25:
        return False, werte
    t = tinte[y0:y1, x0:x1]
    # gefüllte Silhouette = Zeilen-Spannweite ∩ Spalten-Spannweite
    zeile = np.zeros_like(t)
    spalte = np.zeros_like(t)
    for i in range(bh):
        r = np.nonzero(t[i])[0]
        if len(r):
            zeile[i, r[0]:r[-1] + 1] = True
    for j in range(bw):
        c = np.nonzero(t[:, j])[0]
        if len(c):
            spalte[c[0]:c[-1] + 1, j] = True
    voll = zeile & spalte
    werte["fuellung"] = round(float(voll.mean()), 2)
    if voll.mean() < 0.8:
        return False, werte
    hell = voll & ~t
    hell[:, hell.mean(0) > 0.85] = False   # Fugen von oben bis unten
    hell[hell.mean(1) > 0.85, :] = False
    if hell.sum() < 0.03 * bw * bh:
        return False, werte
    yy, xx = np.nonzero(hell)
    huelle = _huelle(list(zip(xx.tolist(), yy.tolist())))
    hf = _flaeche(huelle)
    if hf < 0.15 * bw * bh:
        return False, werte
    if len(huelle) > 40:   # vereinfachen: jeden n-ten Punkt
        huelle = huelle[:: max(1, len(huelle) // 40)]
    best = 0.0
    n = len(huelle)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                best = max(best, _flaeche([huelle[i], huelle[j], huelle[k]]))
    werte["dreieck_anteil"] = round(best / hf, 2)
    return best / hf >= 0.8, werte


def pruefe_dreieck_im_quadrat(svg_bytes, groesse, art):
    if art != "zeichen":
        return [], {}
    treffer, werte = dreieck_im_quadrat(svg_bytes, groesse)
    if not treffer:
        return [], werte
    return [befund("P8", "P0", "Verwechslungsfalle Dreieck im Quadrat (Warndreieck) – nicht begründbar, Form ändern "
                   "(Dreieck aus dem Quadrat holen, gestaffelte Bretter, liegendes Rechteck). Regel: " + KLISCHEE_REGEL_DREIECK,
                   begruendet=False)], werte


# ---------------------------------------------------------------- Wort lesbar (OCR; Kritik Runde 2: „ho▮zmann“)

_OCR_GLEICH = str.maketrans({"i": "l", "1": "l", "|": "l", "!": "l", "í": "l", "0": "o", "5": "s"})


def _ocr_norm(text):
    return re.sub(r"[^a-zäöüß]", "", text.lower().translate(_OCR_GLEICH))


def name_aus_route(pfad):
    """route.json neben logo/: Feld wortzeichen, sonst firma (alle Wörter ab 4 Buchstaben gelten als Kandidat)."""
    ordner = os.path.dirname(os.path.abspath(pfad))
    for kand in (os.path.join(ordner, "route.json"), os.path.join(os.path.dirname(ordner), "route.json")):
        if os.path.exists(kand):
            try:
                r = json.load(open(kand, encoding="utf-8"))
            except ValueError:
                return None
            return r.get("wortzeichen") or r.get("firma")
    return None


def ocr_lesen(svg_bytes, groesse, hoehe=140):
    """Wortzeichen schwarz auf Weiß rendern und mit tesseract lesen. Gibt Liste gelesener Zeilen zurück
    (ganzes Logo und jeder Teil rechts einer breiten Lücke, damit ein Bildzeichen links die Erkennung nicht stört)."""
    tess = shutil.which("tesseract")
    if not tess:
        return None
    b, h = groesse
    s = hoehe / h
    rgba = render(svg_bytes, max(1, int(b * s)), int(hoehe))
    tinte = rgba[..., 3] > 127
    spalten = tinte.any(0)
    stuecke = [0]
    leer = 0
    for x, v in enumerate(spalten):
        if not v:
            leer += 1
        else:
            if leer > 0.12 * hoehe and x > 0:
                stuecke.append(x)
            leer = 0
    gelesen = []
    with tempfile.TemporaryDirectory() as d:
        for x in stuecke:
            t = tinte[:, x:]
            ys = np.nonzero(t.any(1))[0]
            if not len(ys):
                continue
            t = t[ys[0]:ys[-1] + 1]
            bild = Image.fromarray(np.where(t, 0, 255).astype("uint8"))
            rand = 40
            leinwand = Image.new("L", (bild.width + 2 * rand, bild.height + 2 * rand), 255)
            leinwand.paste(bild, (rand, rand))
            ziel = os.path.join(d, "w%d.png" % x)
            leinwand.save(ziel)
            for psm in ("7", "8"):
                r = subprocess.run([tess, ziel, "stdout", "--psm", psm, "-l", "eng"], capture_output=True, text=True)
                if r.stdout.strip():
                    gelesen.append(r.stdout.strip())
    return gelesen


def pruefe_wort_lesbar(pfad, svg_bytes, groesse, art, name=None):
    if art != "wort":
        return [], {}
    name = name or name_aus_route(pfad)
    if not name:
        return [], {"wort_lesbar": "nicht geprüft (kein Name: --name oder route.json)"}
    gelesen = ocr_lesen(svg_bytes, groesse)
    if gelesen is None:
        return [befund("P11", "P2", "Wort lesbar nicht geprüft – tesseract fehlt (apt-get install -y tesseract-ocr)")], \
            {"wort_lesbar": "nicht geprüft"}
    kandidaten = [w for w in re.split(r"[\s·,]+", name) if len(_ocr_norm(w)) >= 4] or [name]
    norm = [_ocr_norm(g) for g in gelesen]
    getroffen = [w for w in kandidaten if any(_ocr_norm(w) in g for g in norm)]
    werte = {"wort_lesbar": bool(getroffen), "ocr": gelesen[:4]}
    if getroffen:
        return [], werte
    return [befund("P11", "P1", "Wort nicht lesbar: OCR liest %s statt „%s“ – ein Buchstabe ist zum Zeichen geworden? "
                   "Stammbreite und Form der Buchstaben erhalten" % (" / ".join("„%s“" % g for g in gelesen[:3]) or "nichts",
                                                                  " / ".join(kandidaten)))], werte


def pruefe_datei(pfad, art="auto", palette=None, beschreibung=None, name=None):
    text = open(pfad, encoding="utf-8", errors="replace").read()
    try:
        wurzel = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as e:
        return {"datei": pfad, "ok": False, "befunde": [befund("P4", "P0", "kein gültiges SVG: %s" % e)], "werte": {}}, None
    groesse = masse(wurzel)
    if not groesse:
        return {"datei": pfad, "ok": False, "befunde": [befund("P4", "P0", "weder viewBox noch Breite/Höhe")], "werte": {}}, None
    ordner, datei = os.path.split(os.path.abspath(pfad))
    if art == "auto":
        art = "zeichen" if datei == "logo-klein.svg" else "gestapelt" if "gestapelt" in datei else art_raten(pfad, *groesse)
    befunde, farben, _ = pruefe_svg_text(pfad, text, wurzel, art, palette)
    b2, werte, bilder = pruefe_bild(text.encode("utf-8"), art, groesse, farben_im_svg(text, verlauf=False))
    if datei == "logo-zeichen.svg" and os.path.exists(os.path.join(ordner, "logo-klein.svg")):
        # 3.90: Mit Kleinfassung muss das große Zeichen nicht bei 16 px bestehen, sonst schleift die Prüfung genau das
        # Detail weg, an dem man die Sache erkennt (Messung 22.12.2026: aus Speichenrädern wurden zwei Löcher).
        for b in b2:
            if b["regel"] == "P1" and b["schwere"] == "P0" and "leer" not in b["text"]:
                b["schwere"] = "P2"
                b["text"] += " – dafür gibt es logo-klein.svg"
    befunde += b2
    befunde += pruefe_geometrie(text, groesse, art)
    befunde += pruefe_klischee(pfad, text, beschreibung)
    b3, w3 = pruefe_dreieck_im_quadrat(text.encode("utf-8"), groesse, art)
    b4, w4 = pruefe_wort_lesbar(pfad, text.encode("utf-8"), groesse, art, name)
    befunde += b3 + b4
    werte.update(w3)
    werte.update(w4)
    werte["art"] = art
    werte["farben"] = sorted(farben)
    ergebnis = {"datei": os.path.abspath(pfad), "art": art, "ok": not any(x["schwere"] == "P0" for x in befunde),
                "befunde": befunde, "werte": werte}
    return ergebnis, (text.encode("utf-8"), groesse, farben)


# ---------------------------------------------------------------- Prüfbild

def blatt(eintraege, ziel):
    """Je Logo eine Zeile: 16/32/64 px echt, 16 px vierfach vergrößert, einfarbig, negativ auf dunkel."""
    zeilen = []
    for name, (svg, (b, h), farben) in eintraege:
        stuecke = []
        for px in (16, 32, 64):
            s = px / max(b, h) if b >= h else px / h
            w, hh = max(1, int(round(b * s))), max(1, int(round(h * s)))
            stuecke.append(Image.fromarray(render(svg, w, hh)))
        gross = stuecke[0].resize((stuecke[0].width * 4, stuecke[0].height * 4), Image.NEAREST)
        s = 160 / max(b, h)
        w, hh = max(1, int(b * s)), max(1, int(h * s))
        rgba = render(svg, w, hh)
        a = rgba[..., 3]
        schwarz = Image.new("RGBA", (w, hh), (0, 0, 0, 0))
        schwarz.putalpha(Image.fromarray(a))
        weiss = Image.new("RGBA", (w, hh), (255, 255, 255, 0))
        weiss.putalpha(Image.fromarray(a))
        zeilen.append((name, stuecke, gross, Image.fromarray(rgba), schwarz, weiss))
    hoehe = sum(max(180, z[3].height + 20) for z in zeilen) + 40
    breite = 1200
    bild = Image.new("RGB", (breite, hoehe), (246, 245, 242))
    d = ImageDraw.Draw(bild)
    d.text((12, 10), "16 / 32 / 64 px echt · 16 px x4 · Farbe · einfarbig · negativ", fill=(60, 60, 60))
    y = 40
    for name, stuecke, gross, farbig, schwarz, weiss in zeilen:
        zh = max(180, farbig.height + 20)
        d.text((12, y), os.path.basename(name)[:40], fill=(30, 30, 30))
        x = 12
        for st in stuecke:
            bild.paste(st, (x, y + 30), st)
            x += st.width + 16
        bild.paste(gross, (x, y + 30), gross)
        x += gross.width + 24
        bild.paste(farbig, (x, y + 10), farbig)
        x += farbig.width + 16
        bild.paste(schwarz, (x, y + 10), schwarz)
        x += schwarz.width + 16
        d.rectangle([x, y, x + weiss.width + 20, y + zh - 10], fill=(28, 30, 34))
        bild.paste(weiss, (x + 10, y + 10), weiss)
        y += zh
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    bild.save(ziel)


# ---------------------------------------------------------------- Paket (P5, P7)

VARIANTEN = ("quer", "zeichen")
FASSUNGEN = ("farbig", "schwarz", "weiss")
LIZENZ = re.compile(r"^(OFL|LICEN[CS]E|LIZENZ)[\w.-]*\.(txt|md)$|^(OFL|LICENSE)$", re.I)


def pruefe_paket(marke):
    fehlt, hinweise = [], []

    def da(rel):
        return os.path.exists(os.path.join(marke, rel))

    for v in VARIANTEN:
        for f in FASSUNGEN:
            stamm = "logo-%s-%s" % (v, f)
            for rel in ("logo/digital/%s.svg" % stamm, "logo/druck/%s.pdf" % stamm, "logo/druck/%s.eps" % stamm):
                if not da(rel):
                    fehlt.append(rel)
            if not any(n.startswith(stamm) and n.endswith(".png") for n in _liste(os.path.join(marke, "logo", "digital"))):
                fehlt.append("logo/digital/%s-<breite>.png" % stamm)
        if not any(n.startswith("logo-%s" % v) and n.endswith(".png") for n in _liste(os.path.join(marke, "logo", "office"))):
            fehlt.append("logo/office/logo-%s-*.png" % v)
    if not any(n.startswith("logo-gestapelt") for n in _liste(os.path.join(marke, "logo", "digital"))):
        hinweise.append("keine gestapelte Fassung (logo-gestapelt-*) – nur nötig, wenn das Zeichen neben dem Namen steht")
    for rel in ("logo/favicon/favicon.svg", "logo/favicon/favicon.ico", "logo/favicon/apple-touch-icon.png",
                "logo/favicon/icon-192.png", "logo/favicon/icon-512.png",
                "farben/farben.json", "farben/farben.html", "tokens/tokens.json", "tokens/tokens.css",
                "brandbook.html", "brandbook.pdf", "marke.md", "LIESMICH.md"):
        if not da(rel):
            fehlt.append(rel)
    schriften = [n for n in _liste(os.path.join(marke, "schrift")) if re.search(r"\.(woff2?|ttf|otf)$", n, re.I)]
    lizenzen = [n for n in _liste(os.path.join(marke, "schrift")) if LIZENZ.match(n)]
    if not schriften:
        fehlt.append("schrift/<Schriftdatei> (WOFF2 + TTF/OTF)")
    if schriften and not lizenzen:
        fehlt.append("schrift/OFL.txt (Lizenzdatei zur Schrift, P7)")
    for n in schriften:
        lz = _schriftlizenz(os.path.join(marke, "schrift", n))
        if lz and not re.search(r"open font license|OFL|apache|ubuntu font|CC0|public domain", lz, re.I):
            hinweise.append("%s: Lizenz „%s“ – kein OFL, Logo-Nutzung im Lizenztext prüfen (wissen/schrift.md)" % (n, lz[:80]))
    if not da("geschaeftsausstattung"):
        hinweise.append("keine geschaeftsausstattung/ – nur ok, wenn nicht beauftragt")
    return {"marke": os.path.abspath(marke), "ok": not fehlt, "fehlt": fehlt, "hinweise": hinweise, "zeit": time.time()}


def _liste(ordner):
    try:
        return sorted(os.listdir(ordner))
    except OSError:
        return []


def _schriftlizenz(pfad):
    if pfad.lower().endswith(".woff2"):
        return None  # woff2 braucht brotli; TTF/OTF reichen zur Prüfung
    try:
        from fontTools.ttLib import TTFont
        f = TTFont(pfad, lazy=True)
        for nid in (13, 14):
            for rec in f["name"].names:
                if rec.nameID == nid:
                    return rec.toUnicode()
    except Exception:  # noqa: BLE001
        return None
    return None


# ---------------------------------------------------------------- Hauptteil

def ci_wurzel(pfad):
    teile = os.path.abspath(pfad).split(os.sep)
    for i in range(len(teile) - 2, 0, -1):
        if teile[i] == "ci" and i + 1 < len(teile):
            return os.sep.join(teile[:i + 2])
    return None


def kurz(pfad, wurzel):
    rel = os.path.relpath(os.path.abspath(pfad), wurzel) if wurzel else os.path.basename(pfad)
    return re.sub(r"[^\w]+", "-", os.path.splitext(rel)[0]).strip("-").lower()[:60] or "logo"


def lade_palette(pfad):
    if not pfad:
        return None
    d = json.load(open(pfad, encoding="utf-8"))
    werte = set()
    for f in d.get("farben", []):
        werte.add(norm_farbe(f.get("hex")))
        for st in f.get("stufen", []):
            werte.add(norm_farbe(st.get("hex")))
    return {w for w in werte if w}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pfad", nargs="?")
    ap.add_argument("--art", default="auto", choices=["auto", "zeichen", "wort"])
    ap.add_argument("--palette")
    ap.add_argument("--beschreibung", help="routen.md o. ä. für den Klischee-Abgleich")
    ap.add_argument("--json")
    ap.add_argument("--blatt")
    ap.add_argument("--paket", help="marke/-Ordner auf Vollständigkeit prüfen")
    ap.add_argument("--name", help="Name, den das Wortzeichen zeigen muss (OCR-Prüfung P11); sonst aus route.json")
    a = ap.parse_args(argv)

    if a.paket:
        erg = pruefe_paket(a.paket)
        w = ci_wurzel(a.paket)
        ziel = a.json or (os.path.join(w, "arbeit", "pruefung", "paket.json") if w else None)
        if ziel:
            os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
            json.dump(erg, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for f in erg["fehlt"]:
            print("FEHLT (P5):", f)
        for h in erg["hinweise"]:
            print("HINWEIS:", h)
        print("Paket %s%s" % ("vollständig" if erg["ok"] else "UNVOLLSTÄNDIG (%d fehlen)" % len(erg["fehlt"]),
                              " → " + ziel if ziel else ""))
        return 0 if erg["ok"] else 1

    if not a.pfad:
        ap.print_usage()
        return 2
    if os.path.isdir(a.pfad):
        dateien = sorted(os.path.join(dp, n) for dp, _, ns in os.walk(a.pfad) for n in ns if n.lower().endswith(".svg"))
    else:
        dateien = [a.pfad]
    if not dateien:
        print("Keine SVG-Dateien gefunden:", a.pfad)
        return 2
    palette = lade_palette(a.palette)
    beschreibung = open(a.beschreibung, encoding="utf-8").read() if a.beschreibung else None
    ergebnisse, fuer_blatt = [], []
    for d in dateien:
        e, roh = pruefe_datei(d, a.art, palette, beschreibung, a.name)
        ergebnisse.append(e)
        if roh:
            fuer_blatt.append((d, roh))
        zeichen = "ok " if e["ok"] else "P0 "
        print("%s %s  (%s, Flächenerhalt %s)" % (zeichen, os.path.relpath(d), e.get("art", "?"), e["werte"].get("flaechenerhalt", "–")))
        for b in e["befunde"]:
            print("    %s %s: %s" % (b["schwere"], b["regel"], b["text"]))
    wurzel = ci_wurzel(a.pfad)
    stamm = kurz(a.pfad, wurzel)
    ziel = a.json or (os.path.join(wurzel, "arbeit", "pruefung", "logo-%s.json" % stamm) if wurzel else None)
    blatt_ziel = a.blatt or (os.path.splitext(ziel)[0] + ".png" if ziel else None)
    gesamt = {"ok": all(e["ok"] for e in ergebnisse), "zeit": time.time(), "dateien": ergebnisse}
    if ziel:
        os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
        json.dump(gesamt, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Bericht:", ziel)
    if blatt_ziel and fuer_blatt:
        blatt(fuer_blatt, blatt_ziel)
        print("Prüfbild:", blatt_ziel)
    p0 = sum(1 for e in ergebnisse for b in e["befunde"] if b["schwere"] == "P0")
    print("%d Datei(en), %d P0" % (len(ergebnisse), p0))
    return 0 if gesamt["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
