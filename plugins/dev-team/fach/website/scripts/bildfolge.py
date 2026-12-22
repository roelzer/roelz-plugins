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
      Findet jede fahrt.json in der Seite und prüft Vollständigkeit und Budget, dazu dass jede Seite mit Fahrt
      je Kapitel einrastet (data-schritte und schritte.js, handwerk.md 1d Punkt 8). Exit 1 bei Fehler.
  bildfolge.py rendern <szene.py> --ziel arbeit/render/bilder [--bilder 90] [--minuten 40] [--res 1080] [--samples 12]
      Rendert die Fahrt mit Blender in Durchgängen grob nach fein (jedes 8. Bild, dann die Mitten) und hält das
      Zeitbudget: Reicht die Zeit für den nächsten Durchgang nicht, hört es mit einer vollständigen, gleichmäßig
      verteilten Fahrt auf (90 → 45 → 23 Bilder) statt mittendrin. Nach Durchgang 1 steht die Hochrechnung für die
      ganze Fahrt in rendern.json und auf dem Bildschirm. Absprache mit szene.py: Aufruf `-- von bis schritt`,
      Umgebung RES, SAMPLES, OUT; jedes Bild als OUT/f_0000.png. Im Hintergrund starten (nohup … &). Das Endbild
      kommt schon im ersten Durchgang. Neustart überspringt fertige Durchgänge, ein halber wird neu gerendert.
      Anlass (13.12.2026): Ein Lauf schätzte aus dem ersten, leichten Bild 10 s; die Bilder im Glas brauchten 110 s,
      die Fahrt 78 min und der Lauf stieß an seine Zeitgrenze.
Abspielen: bibliothek/_kern/bildfolge.js. Verändert keine Eingabedatei.
"""
import argparse
import glob
import json
import os
import re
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


def _einrasten(site):
    """Eine Seite mit Fahrt rastet je Kapitel ein (handwerk.md 1d Punkt 8): Bühne mit Haltepunkten und schritte.js."""
    fehler = []
    for h in glob.glob(os.path.join(site, "**", "*.html"), recursive=True):
        text = open(h, encoding="utf-8", errors="replace").read()
        if "data-bildfolge" not in text and "fahrt.json" not in text:
            continue
        if not re.search(r"data-schritte\s*=\s*[\"']\s*[01]?\.?\d", text) or "schritte.js" not in text:
            fehler.append("%s: Die Fahrt rastet nicht je Kapitel ein – Bühne mit data-buehne, Kapitel-Standbilder in "
                          "data-schritte und _kern/schritte.js einbinden (handwerk.md 1d Punkt 8)" % h)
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
    fehler += _einrasten(a.site)
    for f in fehler:
        print("FEHLER " + f)
    if not fehler:
        print("Bildfolgen in Ordnung: %d" % len(fahrten))
    return 1 if fehler else 0


def durchgaenge(n):
    """Reihenfolge grob nach fein: jedes 8., dann die Mitten dazwischen (4er, 2er, 1er Abstand).
    Nach jedem fertigen Durchgang liegt eine gleichmäßig verteilte, vollständige Fahrt vor."""
    return [(0, 8), (4, 8), (2, 4), (1, 2)] if n > 1 else [(0, 1)]


def _fertig(ziel, f):
    return os.path.exists(os.path.join(ziel, "f_%04d.png" % f))


def rendern(a, lauf=None, uhr=None):
    import subprocess
    import time
    uhr = uhr or time.monotonic
    blender = a.blender or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "video", "scripts", "blender.sh")
    lauf = lauf or (lambda von, bis, schritt, env: subprocess.run(
        ["bash", blender, os.path.abspath(a.szene), "--", str(von), str(bis), str(schritt)], env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT).returncode)
    os.makedirs(a.ziel, exist_ok=True)
    env = dict(os.environ, RES=str(a.res), SAMPLES=str(a.samples), OUT=os.path.abspath(a.ziel),
               RENDER_MINUTEN=str(max(a.minuten * 2, 60)))  # eigenes Budget hier, blender.sh soll nicht dazwischengehen
    start, budget = uhr(), a.minuten * 60
    stand_pfad = os.path.join(a.ziel, "rendern.json")
    stand = {"bilder": a.bilder, "budget_min": a.minuten, "durchgaenge_fertig": 0, "s_je_bild": None}

    def melden(text):
        stand["text"] = text
        with open(stand_pfad, "w", encoding="utf-8") as f:
            json.dump(stand, f, ensure_ascii=False, indent=1)
        print(text, flush=True)

    je_bild = None
    for nr, (anfang, abstand) in enumerate(durchgaenge(a.bilder), 1):
        bilder = list(range(anfang, a.bilder, abstand))
        aufrufe = [(anfang, a.bilder - 1, abstand)]
        if nr == 1 and a.bilder - 1 not in bilder:   # Endbild gleich im ersten Durchgang: jede Fahrt endet am Ziel
            bilder.append(a.bilder - 1); aufrufe.append((a.bilder - 1, a.bilder - 1, 1))
        if all(_fertig(a.ziel, f) for f in bilder):
            stand["durchgaenge_fertig"] = nr
            continue
        rest = budget - (uhr() - start)
        if je_bild is not None and je_bild * len(bilder) > rest:
            melden("Zeitbudget reicht nicht für Durchgang %d (%d Bilder, ca. %d min, übrig %d min) – Stopp mit %d Bildern. "
                   "Packen: bildfolge.py packen %s --ziel site/fahrt --handy-aus-mitte"
                   % (nr, len(bilder), je_bild * len(bilder) / 60, max(rest, 0) / 60, _anzahl(a.ziel), a.ziel))
            return 0
        t0 = uhr()
        if any(lauf(von, bis, schritt, env) != 0 for von, bis, schritt in aufrufe):
            melden("FEHLER: Blender brach in Durchgang %d ab – Szene einzeln prüfen: bash blender.sh %s -- %d %d 1"
                   % (nr, a.szene, bilder[0], bilder[0]))
            return 1
        je_bild = (uhr() - t0) / len(bilder)
        stand.update(durchgaenge_fertig=nr, s_je_bild=round(je_bild, 1))
        gesamt = je_bild * a.bilder / 60
        melden("Durchgang %d fertig: %d Bilder, %.0f s je Bild, ganze Fahrt ca. %.0f min (Budget %d min)%s"
               % (nr, _anzahl(a.ziel), je_bild, gesamt, a.minuten,
                  " – zu lang für alle Bilder: es endet mit weniger Bildern (Seite blendet über); für alle Bilder --samples 8 oder mehr --minuten (Abpraller nicht kürzen, 3d-leistung.md)"
                  if nr == 1 and gesamt > a.minuten else ""))
    melden("Fertig: alle %d Bilder in %.0f min" % (_anzahl(a.ziel), (uhr() - start) / 60))
    return 0


def _anzahl(ziel):
    return len([p for p in os.listdir(ziel) if p.startswith("f_") and p.endswith(".png")])


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    u = a.add_subparsers(dest="befehl", required=True)
    r = u.add_parser("rendern")
    r.add_argument("szene")
    r.add_argument("--bilder", type=int, default=90)
    r.add_argument("--minuten", type=float, default=40)
    r.add_argument("--ziel", required=True)
    r.add_argument("--res", type=int, default=1080)
    r.add_argument("--samples", type=int, default=12)
    r.add_argument("--blender")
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
    return {"packen": packen, "pruefen": pruefen, "rendern": rendern}[args.befehl](args)


if __name__ == "__main__":
    sys.exit(main())
