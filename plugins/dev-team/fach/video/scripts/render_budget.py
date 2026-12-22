#!/usr/bin/env python3
"""Startet ein Blender-Szenen-Skript mit Zeitbudget. Aufruf nur über blender.sh: render_budget.py <szene.py> [args]

Anlass (Messung 22.12.2026): Ein Website-Lauf wartete 23 von 59 Minuten auf Blender-Bilder, ein Video-Lauf wurde
in 100 Minuten nicht fertig. Eine Regel im Text half nicht, darum zählt das Skript mit:
  - jedes Bild rechnet höchstens RENDER_BILD_S Sekunden (Cycles hört dann auf und entrauscht), Website 60, Video 90
  - alle Renderläufe eines Auftrags zusammen höchstens RENDER_MINUTEN, Website, Logo und design/ 10, Video 30
Ist die Zeit verbraucht, endet der Lauf mit Exit 4. Stand: <auftrag>/arbeit/render-zeit.json.
bildfolge.py bringt sein eigenes Zeitbudget mit und setzt RENDER_MINUTEN passend.
"""
import fcntl
import json
import os
import re
import runpy
import sys
import time


def auftrag(pfad):
    """(Auftragsordner, Minuten, Sekunden je Bild) zum Pfad des Szenen-Skripts."""
    m = re.match(r"(.*/(website|video|ci)/[^/]+)/", pfad) or re.match(r"(.*/(design))/", pfad)
    if not m:
        return os.path.dirname(pfad), 10, 60
    return (m.group(1), 30, 90) if m.group(2) == "video" else (m.group(1), 10, 60)


def buchen(datei, sekunden):
    """Addiert Sekunden zum Stand und gibt die Summe zurück (gesperrt, weil Läufe parallel sein können)."""
    os.makedirs(os.path.dirname(datei), exist_ok=True)
    with open(datei, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            stand = json.load(f)
        except ValueError:
            stand = {"sekunden": 0, "bilder": 0}
        if sekunden:
            stand = {"sekunden": round(stand["sekunden"] + sekunden, 1), "bilder": stand["bilder"] + 1}
            f.seek(0)
            f.truncate()
            json.dump(stand, f)
        return stand["sekunden"]


def zahl(name, vorgabe):
    try:
        return float(os.environ.get(name, "") or vorgabe)
    except ValueError:
        return float(vorgabe)


def main():
    skript = os.path.realpath(sys.argv[1])
    ordner, minuten, je_bild = auftrag(skript)
    minuten, je_bild = zahl("RENDER_MINUTEN", minuten), zahl("RENDER_BILD_S", je_bild)
    datei = os.path.join(ordner, "arbeit", "render-zeit.json")
    grenze = minuten * 60

    def schluss():
        print("RENDERZEIT VERBRAUCHT (%.0f Minuten für diesen Auftrag). Nimm die vorhandenen Bilder, einen Ausschnitt "
              "daraus oder ein freies Foto und bau fertig. Mehr Zeit nur, wenn der Auftrag sie hergibt: RENDER_MINUTEN=…"
              % minuten, file=sys.stderr, flush=True)
        os._exit(4)

    if buchen(datei, 0) >= grenze:
        schluss()

    import bpy
    from bpy.app.handlers import persistent
    lauf = {}

    @persistent
    def vor(*_):
        rest = grenze - buchen(datei, 0)
        if rest <= 0:
            schluss()
        lauf["t"] = time.time()
        for s in bpy.data.scenes:
            if s.render.engine == "CYCLES":
                grenzen = [je_bild, rest] + ([s.cycles.time_limit] if s.cycles.time_limit > 0 else [])
                s.cycles.time_limit = max(2, min(grenzen))
                s.cycles.use_denoising = True

    @persistent
    def nach(*_):
        if "t" in lauf:
            summe = buchen(datei, time.time() - lauf.pop("t"))
            print("Renderzeit: %.1f von %.0f Minuten" % (summe / 60, minuten), flush=True)

    @persistent
    def bild(*_):
        # Bildfolge (animation=True): je Bild buchen und bei verbrauchter Zeit aufhören
        if "t" in lauf:
            summe = buchen(datei, time.time() - lauf["t"])
            lauf["t"] = time.time()
            if summe >= grenze and lauf.get("bilder", 0):
                schluss()
            lauf["bilder"] = lauf.get("bilder", 0) + 1

    bpy.app.handlers.render_init.append(vor)
    bpy.app.handlers.render_write.append(bild)
    bpy.app.handlers.render_complete.append(nach)
    bpy.app.handlers.render_cancel.append(nach)
    sys.argv = [skript] + sys.argv[2:]
    sys.path.insert(0, os.path.dirname(skript))
    runpy.run_path(skript, run_name="__main__")


if __name__ == "__main__":
    main()
