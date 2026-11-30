#!/usr/bin/env python3
"""Design-Tokens für den Website-Bauer: farben.json + Schriften + Logo-Pfade → tokens.json (W3C-Format) + tokens.css.

Aufruf:
  python3 tokens.py --farben ci/<name>/marke/farben/farben.json \
                    --schrift-titel "Fraunces" --schrift-text "Source Sans 3" \
                    [--rollen "primaer=Eiche,text=Tinte,grund=Papier,akzent=Signal"] \
                    [--radius 4] [--ziel ci/<name>/marke/tokens]

Format: Design Tokens Community Group (Stand 2025.10): jedes Blatt hat $type und $value;
Farben als {colorSpace: "oklch", components: [L, C, H], hex: "#…"}, Maße als {value, unit}.
CSS: Custom Properties mit Präfix --marke- (z. B. --marke-farbe-primaer, --marke-schrift-titel).
Der Website-Bauer liest ci/<name>/marke/ als „was der Auftraggeber schon hat“.
"""

import argparse
import json
import os
import re
import sys

ABSTAENDE = [4, 8, 12, 16, 24, 32, 48, 64, 96]
FALLBACK = {"serif": "Georgia, 'Times New Roman', serif", "sans": "system-ui, -apple-system, 'Segoe UI', sans-serif"}


def schluessel(name):
    s = name.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def farbe_token(hexwert, oklch_werte, beschreibung=None):
    t = {"$type": "color", "$value": {"colorSpace": "oklch", "components": oklch_werte, "hex": hexwert}}
    if beschreibung:
        t["$description"] = beschreibung
    return t


def bauen(farben, titel, text, rollen=None, radius=4, logos=None, fallback_titel="sans", fallback_text="sans"):
    nach_name = {f["name"]: f for f in farben}
    tok = {"color": {"marke": {}, "rolle": {}}, "font": {"family": {}}, "space": {}, "radius": {}}
    for f in farben:
        k = schluessel(f["name"])
        tok["color"]["marke"][k] = farbe_token(f["hex"], f["oklch_werte"], f.get("herkunft"))
        for st in f.get("stufen", []):
            m = re.match(r"oklch\(([\d.]+)% ([\d.]+) ([\d.]+)\)", st["oklch"])
            werte = [round(float(m.group(1)) / 100, 4), float(m.group(2)), float(m.group(3))] if m else [0, 0, 0]
            tok["color"]["marke"]["%s-%s" % (k, st["stufe"])] = farbe_token(st["hex"], werte)
    for rolle, name in (rollen or {}).items():
        if name not in nach_name:
            raise ValueError("Rolle %s: Farbe „%s“ gibt es nicht in farben.json" % (rolle, name))
        tok["color"]["rolle"][rolle] = {"$type": "color", "$value": "{color.marke.%s}" % schluessel(name)}
    tok["font"]["family"]["titel"] = {"$type": "fontFamily", "$value": [titel] + [x.strip(" '") for x in FALLBACK[fallback_titel].split(",")]}
    tok["font"]["family"]["text"] = {"$type": "fontFamily", "$value": [text] + [x.strip(" '") for x in FALLBACK[fallback_text].split(",")]}
    for i, px in enumerate(ABSTAENDE, 1):
        tok["space"][str(i)] = {"$type": "dimension", "$value": {"value": px, "unit": "px"}}
    tok["radius"]["basis"] = {"$type": "dimension", "$value": {"value": radius, "unit": "px"}}
    if logos:
        tok["$extensions"] = {"de.roelz.ci": {"logo": logos}}
    return tok


def css(tok):
    zeilen = [":root {"]
    for k, t in tok["color"]["marke"].items():
        v = t["$value"]
        zeilen.append("  --marke-farbe-%s: %s; /* oklch(%.1f%% %.3f %.1f) */" % (k, v["hex"], v["components"][0] * 100, v["components"][1], v["components"][2]))
    for rolle, t in tok["color"]["rolle"].items():
        ziel = t["$value"].strip("{}").split(".")[-1]
        zeilen.append("  --marke-farbe-%s: var(--marke-farbe-%s);" % (rolle, ziel))
    for rolle, t in tok["font"]["family"].items():
        fam = ", ".join("'%s'" % f if (i == 0 or " " in f) and not f.startswith("-") else f for i, f in enumerate(t["$value"]))
        zeilen.append("  --marke-schrift-%s: %s;" % (rolle, fam))
    for k, t in tok["space"].items():
        zeilen.append("  --marke-abstand-%s: %s%s;" % (k, t["$value"]["value"], t["$value"]["unit"]))
    r = tok["radius"]["basis"]["$value"]
    zeilen.append("  --marke-radius: %s%s;" % (r["value"], r["unit"]))
    zeilen.append("}")
    return "\n".join(zeilen) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--farben", required=True)
    ap.add_argument("--schrift-titel", required=True)
    ap.add_argument("--schrift-text", required=True)
    ap.add_argument("--titel-art", default="sans", choices=["sans", "serif"])
    ap.add_argument("--text-art", default="sans", choices=["sans", "serif"])
    ap.add_argument("--rollen", default="", help="primaer=Name,text=Name,grund=Name,akzent=Name")
    ap.add_argument("--radius", type=float, default=4)
    ap.add_argument("--ziel", default=".")
    a = ap.parse_args(argv)
    farben = json.load(open(a.farben, encoding="utf-8"))["farben"]
    rollen = dict(x.split("=", 1) for x in a.rollen.split(",") if "=" in x)
    logos = {"quer": "../logo/digital/logo-quer-farbig.svg", "zeichen": "../logo/digital/logo-zeichen-farbig.svg",
             "negativ": "../logo/digital/logo-quer-weiss.svg", "favicon": "../logo/favicon/favicon.svg"}
    try:
        tok = bauen(farben, a.schrift_titel, a.schrift_text, rollen, a.radius, logos, a.titel_art, a.text_art)
    except ValueError as e:
        print("Fehler:", e)
        return 2
    os.makedirs(a.ziel, exist_ok=True)
    json.dump(tok, open(os.path.join(a.ziel, "tokens.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(a.ziel, "tokens.css"), "w", encoding="utf-8").write(css(tok))
    print("→", os.path.join(a.ziel, "tokens.json"), "und tokens.css (%d Farben)" % len(tok["color"]["marke"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
