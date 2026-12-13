#!/usr/bin/env python3
"""Vorab gerenderte Kamerafahrt (Blender) für die Seite packen – die Technik der Apple-Produktseiten.

Anlass (Messung 10.12.2026): Die Erklär-Reise aus three.js-Grundformen kam im Blindvergleich gegen Simons eigenen
Entwurf nur auf Körper 5/10 und Maßstab 4/10 („Lego-Haus“). Dieselbe Szene in Blender Cycles mit Glas, Licht und
Spiegelung wirkt fotoreal und läuft im Browser ohne WebGL flüssig (AirPods 52 fps ohne Grafikkarte, 3d-leistung.md).

  bildfolge.py packen <bilder-ordner> --ziel site/fahrt [--handy <ordner> | --handy-aus-mitte]
                      [--breite 1280] [--qualitaet 70] [--budget-mb 12] [--poster ende|anfang]
      Wandelt die gerenderten Einzelbilder (png/jpg, nach Namen sortiert) in WebP ohne Metadaten, legt
      d/0001.webp … (Laptop), h/0001.webp … (Handy, hochkant), poster.jpg (Standbild für noscript, reduzierte
      Bewegung und langsame Verbindung) und fahrt.json an. Bricht mit Exit 1 ab, wenn das Datenbudget überschritten ist.
      --handy-aus-mitte schneidet das Handy-Bild hochkant (9:16) aus der Bildmitte – dafür quadratisch oder 4:5
      rendern und das Motiv mittig halten.
      Zu kleine Bilder (Laptop unter 1080 px, Handy unter 540 px breit) sind ein Fehler: sie wirken unscharf.
  bildfolge.py pruefen <site>
      Findet jede fahrt.json in der Seite und prüft Vollständigkeit und Budget. Exit 1 bei Fehler.
Abspielen: bibliothek/_kern/bildfolge.js. Verändert keine Eingabedatei.
"""
import argparse
import glob
import json
import os
import sys

try:
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("Pillow fehlt: python3 -m pip install pillow (kostenlos)")

BILD = (".png", ".jpg", ".jpeg", ".webp")


def _liste(ordner):
    l = sorted(p for p in glob.glob(os.path.join(ordner, "*")) if p.lower().endswith(BILD))
    if not l:
        raise SystemExit("Keine Bilder in %s" % ordner)
    return l


def _hochkant_mitte(img):
    w, h = img.size
    zb = min(w, round(h * 9 / 16))
    links = (w - zb) // 2
    return img.crop((links, 0, links + zb, h))


def _schreiben(quellen, ziel, breite, qualitaet, zuschnitt=None):
    os.makedirs(ziel, exist_ok=True)
    summe, mass = 0, None
    for i, q in enumerate(quellen, 1):
        with Image.open(q) as roh:
            img = roh.convert("RGB")  # ohne Alpha und ohne Metadaten (sicherheit.md)
        if zuschnitt:
            img = zuschnitt(img)
        if img.width > breite:
            img = img.resize((breite, round(img.height * breite / img.width)), Image.LANCZOS)
        p = os.path.join(ziel, "%04d.webp" % i)
        img.save(p, "WEBP", quality=qualitaet, method=6)
        summe += os.path.getsize(p)
        mass = img.size
    return summe, mass


def packen(a):
    quellen = _liste(a.bilder)
    os.makedirs(a.ziel, exist_ok=True)
    mb = lambda b: round(b / 1e6, 2)
    d_byte, d_mass = _schreiben(quellen, os.path.join(a.ziel, "d"), a.breite, a.qualitaet)
    info = {"bilder": len(quellen), "desktop": "d/%04d.webp", "breite": d_mass[0], "hoehe": d_mass[1],
            "mb_desktop": mb(d_byte), "poster": "poster.jpg"}
    h_quellen = None
    if a.handy:
        h_quellen = _liste(a.handy)
        if len(h_quellen) != len(quellen):
            raise SystemExit("Handy-Folge hat %d Bilder, Laptop-Folge %d – beide müssen gleich lang sein." % (len(h_quellen), len(quellen)))
        h_byte, h_mass = _schreiben(h_quellen, os.path.join(a.ziel, "h"), round(a.breite * 0.6), a.qualitaet)
    elif a.handy_aus_mitte:
        h_quellen = quellen
        h_byte, h_mass = _schreiben(quellen, os.path.join(a.ziel, "h"), round(a.breite * 0.6), a.qualitaet, _hochkant_mitte)
    if h_quellen:
        info.update({"handy": "h/%04d.webp", "handy_breite": h_mass[0], "handy_hoehe": h_mass[1], "mb_handy": mb(h_byte)})
    with Image.open(quellen[-1 if a.poster == "ende" else 0]) as roh:
        img = roh.convert("RGB")
    if img.width > a.breite:
        img = img.resize((a.breite, round(img.height * a.breite / img.width)), Image.LANCZOS)
    img.save(os.path.join(a.ziel, "poster.jpg"), "JPEG", quality=82, optimize=True, progressive=True)
    info["budget_mb"] = a.budget_mb
    with open(os.path.join(a.ziel, "fahrt.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    print("Bildfolge: %d Bilder, Laptop %.2f MB%s → %s" % (
        len(quellen), info["mb_desktop"], (", Handy %.2f MB" % info["mb_handy"]) if h_quellen else ", ohne Handy-Folge",
        os.path.join(a.ziel, "fahrt.json")))
    fehler = _budget(info) + _groesse(info)
    for f in fehler:
        print("FEHLER " + f)
    return 1 if fehler else 0


def _budget(info):
    fehler = []
    if info["mb_desktop"] > info["budget_mb"]:
        fehler.append("Laptop-Folge %.2f MB über dem Budget %s MB – weniger Bilder, kleinere Breite oder --qualitaet senken"
                      % (info["mb_desktop"], info["budget_mb"]))
    if info.get("mb_handy", 0) > info["budget_mb"] / 2:
        fehler.append("Handy-Folge %.2f MB über dem halben Budget %s MB" % (info["mb_handy"], info["budget_mb"] / 2))
    return fehler


def _groesse(info):
    fehler = []
    if info["breite"] < 1080:
        fehler.append("Laptop-Bilder nur %d px breit – mindestens 1080 px (quadratisch 1080×1080 rendern), sonst wirkt die Fahrt unscharf" % info["breite"])
    if "handy_breite" in info and info["handy_breite"] < 540:
        fehler.append("Handy-Bilder nur %d px breit – mindestens 540 px: quadratisch 1080×1080 rendern (--handy-aus-mitte) oder eine eigene Hochkant-Folge" % info["handy_breite"])
    return fehler


def pruefen(a):
    fahrten = glob.glob(os.path.join(a.site, "**", "fahrt.json"), recursive=True)
    if not fahrten:
        print("Keine fahrt.json in %s" % a.site)
        return 0
    fehler = []
    for j in fahrten:
        ordner = os.path.dirname(j)
        try:
            info = json.load(open(j, encoding="utf-8"))
            int(info["bilder"]), info["desktop"], info["breite"]
        except (ValueError, KeyError, TypeError) as e:
            fehler.append("%s: unlesbar oder unvollständig (%s) – neu packen" % (j, e))
            continue
        for art in ("desktop", "handy"):
            if art in info:
                fehlt = [i for i in range(1, info["bilder"] + 1) if not os.path.exists(os.path.join(ordner, info[art] % i))]
                if fehlt:
                    fehler.append("%s: %s-Bild %d fehlt" % (j, art, fehlt[0]))
        if not os.path.exists(os.path.join(ordner, info.get("poster", "poster.jpg"))):
            fehler.append("%s: Standbild (poster) fehlt" % j)
        if "handy" not in info:
            fehler.append("%s: keine Handy-Folge (hochkant) – am Handy ist die Fahrt hochkant gedacht (handwerk.md 1d)" % j)
        fehler += ["%s: %s" % (j, f) for f in _budget(info) + _groesse(info)]
    for f in fehler:
        print("FEHLER " + f)
    if not fehler:
        print("Bildfolgen in Ordnung: %d" % len(fahrten))
    return 1 if fehler else 0


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    u = a.add_subparsers(dest="befehl", required=True)
    p = u.add_parser("packen")
    p.add_argument("bilder")
    p.add_argument("--ziel", required=True)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--handy")
    g.add_argument("--handy-aus-mitte", action="store_true")
    p.add_argument("--breite", type=int, default=1280)
    p.add_argument("--qualitaet", type=int, default=70)
    p.add_argument("--budget-mb", type=float, default=12)
    p.add_argument("--poster", choices=("ende", "anfang"), default="ende")
    q = u.add_parser("pruefen")
    q.add_argument("site")
    args = a.parse_args(argv)
    return packen(args) if args.befehl == "packen" else pruefen(args)


if __name__ == "__main__":
    sys.exit(main())
