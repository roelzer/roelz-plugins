#!/usr/bin/env python3
"""Startet ein Blender-Szenen-Skript mit Zeitbudget. Aufruf nur über blender.sh: render_budget.py <szene.py> [args]

Anlass (Messung 22.12.2026): Ein Website-Lauf wartete 23 von 59 Minuten auf Blender-Bilder, ein Video-Lauf wurde
in 100 Minuten nicht fertig. Eine Regel im Text half nicht, darum zählt das Skript mit:
  - jedes Bild rechnet höchstens RENDER_BILD_S Sekunden (Cycles hört dann auf und entrauscht), 60
  - alle Renderläufe eines Auftrags zusammen höchstens RENDER_MINUTEN, Website, Logo und design/ 10, Video 15;
    „umfang: schnell“ bzw. „klein“ in arbeit/umfang.md: 3 Minuten, 30 Sekunden je Bild
Ist die Zeit verbraucht, endet der Lauf mit Exit 4. Stand: <auftrag>/arbeit/render-zeit.json.
Mehr Zeit für einen großen Auftrag: „umfang: gründlich“ mit „quelle: <Simons Satz>“ in arbeit/umfang.md (Video
dann 60), damit gilt auch RENDER_MINUTEN=600 und hebt die Grenze je Bild (auf ein Fünftel davon).
Nach einer Stunde Pause beginnt die Zählung neu (Nacharbeit, nächster Auftrag im selben Ordner). Läufe reservieren
ihre Zeit vorab, damit parallele Läufe das Budget nicht mehrfach ausgeben.
RENDER_MINUTEN=aus zählt nicht mit: nur für bildfolge.py, das sein eigenes Zeitbudget hat.
"""
import fcntl
import json
import os
import re
import runpy
import sys
import time

PAUSE_S = 3600


def auftrag(pfad):
    """(Auftragsordner, Minuten, Sekunden je Bild, mehr erlaubt) zum Pfad des Szenen-Skripts."""
    m = re.match(r"(.*/(website|video|ci)/[^/]+)/", pfad) or re.match(r"(.*/(design))/", pfad)
    if not m:
        return os.path.dirname(pfad), 10, 60, False
    text = ""
    for datei in ("umfang.md", os.path.join("arbeit", "umfang.md")):
        try:
            with open(os.path.join(m.group(1), datei), encoding="utf-8") as f:
                text += f.read() + "\n"
        except OSError:
            pass
    umfang = [u.lower() for u in re.findall(r"^\s*umfang:\s*(\w+)", text, re.M | re.I)]
    voll = bool({"gründlich", "gruendlich", "voll"} & set(umfang)) and bool(re.search(r"^\s*quelle:\s*\S.{3,}", text, re.M | re.I))
    if m.group(2) == "video":
        return m.group(1), (60 if voll else 15), (90 if voll else 60), voll
    kurz = not voll and bool({"schnell", "klein"} & set(umfang))
    return m.group(1), (3 if kurz else 10), (30 if kurz else 60), voll


def buchen(datei, sekunden, bilder=0, start=False):
    """Addiert Sekunden zum Stand und gibt die Summe zurück (gesperrt, weil Läufe parallel sein können)."""
    os.makedirs(os.path.dirname(datei), exist_ok=True)
    with open(datei, "a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            stand = json.load(f)
        except ValueError:
            stand = {}
        if start and time.time() - stand.get("zuletzt", 0) > PAUSE_S:  # nur beim Start, nie mitten in einem langen Bild
            stand = {"zuletzt": 0}
        summe = max(0, stand.get("sekunden", 0) + sekunden)
        if sekunden or bilder or start:
            f.seek(0)
            f.truncate()
            json.dump({"sekunden": round(summe, 1), "bilder": stand.get("bilder", 0) + bilder, "zuletzt": int(time.time())}, f)
        return summe


def zahl(name, vorgabe):
    try:
        return float(os.environ.get(name, "") or vorgabe)
    except ValueError:
        return float(vorgabe)


def main():
    skript = os.path.realpath(sys.argv[1])
    ordner, minuten, je_bild, voll = auftrag(skript)
    sys.argv = [skript] + sys.argv[2:]
    sys.path.insert(0, os.path.dirname(skript))
    if os.environ.get("RENDER_MINUTEN") == "aus":
        runpy.run_path(skript, run_name="__main__")
        return
    mehr = zahl("RENDER_MINUTEN", minuten)
    if mehr > minuten and not voll:
        # Messung 22.12.2026: Der Video-Lauf hob sein Budget selbst auf 60 Minuten und hatte danach keinen Film.
        print("RENDER_MINUTEN=%g gilt nicht, es bleibt bei %d Minuten. Mehr nur, wenn Simon die gründliche Fassung will: "
              "arbeit/umfang.md mit „umfang: gründlich“ und „quelle: <sein Satz>“." % (mehr, minuten), file=sys.stderr, flush=True)
        mehr = minuten
    if mehr > minuten:
        je_bild = max(je_bild, mehr * 60 / 5)
    minuten, je_bild = mehr, zahl("RENDER_BILD_S", je_bild)
    datei = os.path.join(ordner, "arbeit", "render-zeit.json")
    grenze = minuten * 60

    def schluss():
        print("RENDERZEIT VERBRAUCHT (%.0f Minuten für diesen Auftrag). Nimm die vorhandenen Bilder, einen Ausschnitt "
              "daraus oder ein freies Foto und bau fertig. Mehr Zeit nur bei „umfang: gründlich“."
              % minuten, file=sys.stderr, flush=True)
        os._exit(4)

    if buchen(datei, 0, start=True) >= grenze:
        schluss()

    import bpy
    from bpy.app.handlers import persistent
    lauf = {}

    @persistent
    def vor(*_):
        rest = grenze - buchen(datei, 0)
        if rest <= 0:
            schluss()
        lauf.update(t=time.time(), vorab=min(je_bild, rest), fertig=0)
        buchen(datei, lauf["vorab"])
        for s in bpy.data.scenes:
            if s.render.engine == "CYCLES":
                grenzen = [je_bild, rest] + ([s.cycles.time_limit] if s.cycles.time_limit > 0 else [])
                s.cycles.time_limit = max(2, min(grenzen))
                s.cycles.use_denoising = True

    def abrechnen(bilder):
        # Vorab reservierte Zeit gegen die wirkliche tauschen
        summe = buchen(datei, time.time() - lauf["t"] - lauf["vorab"], bilder)
        lauf.update(t=time.time(), vorab=0)
        return summe

    @persistent
    def bild(*_):
        # Nach jedem geschriebenen Bild, also auch mitten in einer Bildfolge (animation=True)
        if "t" in lauf:
            summe = abrechnen(1)
            lauf["fertig"] += 1
            if summe >= grenze and lauf["fertig"] > 1:
                schluss()

    @persistent
    def nach(*_):
        if "t" in lauf:
            summe = abrechnen(0 if lauf["fertig"] else 1)
            del lauf["t"]
            print("Renderzeit: %.1f von %.0f Minuten" % (summe / 60, minuten), flush=True)

    bpy.app.handlers.render_init.append(vor)
    bpy.app.handlers.render_write.append(bild)
    bpy.app.handlers.render_complete.append(nach)
    bpy.app.handlers.render_cancel.append(nach)
    runpy.run_path(skript, run_name="__main__")


if __name__ == "__main__":
    main()
