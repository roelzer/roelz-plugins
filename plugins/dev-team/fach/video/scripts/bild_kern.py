"""Ein gerechnetes Bild für einen Startbildschirm: Studio, Licht, Kamera, Schildlagen. Du schreibst nur das Modell.
Beispiel: wissen/design/start/modell/szene.py (Gärtnerei). Körper und Material: Kopf von szene_kern.py.

  bash <P>/fach/video/scripts/blender.sh design/referenz/szene.py grob    beide Formate klein, etwa 30 Sekunden
  bash <P>/fach/video/scripts/blender.sh design/referenz/szene.py fein    bild-quer.jpg, bild-hoch.jpg, lage.json

  B = Bild(__file__, grund="#1f4a3c")            Grundfarbe = Farbe des Betriebs, die Seite nimmt dieselbe
  … Modell bauen, Einheit frei (etwa 10 breit), z nach oben, vorn ist -y …
  B.schild("Name", (x, y, z))                    Lage für ein Schild in der Seite
  B.los(blick=(-22, 30), hoch=(-45, 38), sonne=(-1, -.35, .8))   Blick von links/oben in Grad, am Handy steiler; Sonne.
                                                 fenster=False nimmt das Fensterlicht weg
LEITWARTE (laufende Messwerte, jede Störung kann kommen): das Modell gesund bauen, nichts rot, und je Teil eine Station anmelden:
  B.station("tank3", [teil, teil, …], (x, y, z))  Teile, die bei Störung rot werden; Punkt = Lage des Schilds (weglassen: ohne Schild)
                                                 schreibt je Station rot-quer-<name>.webp und rot-hoch-<name>.webp, deckungsgleich mit dem Bild:
                                                 die Seite blendet bei Störung genau diese ein. Alles in einem Aufruf, grob nur für quer.
fehlt() = Stoff für das Fehlende oder Kaputte: leuchtet rot, sonst ist im Bild nichts rot. umriss(kasten-Maße) = fehlendes Teil als rote Kanten.
"""
import json
import math
import sys
from pathlib import Path

import szene_kern as K
from szene_kern import *          # noqa: F401,F403  Körper und Material für das Szenen-Skript
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

FORMATE = {"quer": ((1600, 1000), (.33, .13, .99, .92)), "hoch": ((900, 1440), (.03, .42, .97, .97))}   # Bildgröße; Feld des Modells


def fehlt(farbe="#f5230c", staerke=.4):
    """Rot, das auch im Schatten rot bleibt, aber noch Licht und Kanten zeigt."""
    return K._bsdf(f"fehlt{farbe}{staerke}", Base_Color=K._lin(farbe), Roughness=.45, Emission_Color=K._lin(farbe), Emission_Strength=staerke)


def umriss(ort, mass, mat, dicke=.03):
    """Rote Kanten eines Quaders: hier gehört etwas hin, das nicht da ist. ort = Mitte unten."""
    x, y, z = ort; b, t, h = (m / 2 for m in mass); z += h; o = []
    for i in (-1, 1):
        for j in (-1, 1):
            o += [K.kasten((x, y + i * t, z + j * h - dicke / 2), (2 * b + dicke, dicke, dicke), mat, fase=0),
                  K.kasten((x + i * b, y, z + j * h - dicke / 2), (dicke, 2 * t + dicke, dicke), mat, fase=0),
                  K.kasten((x + i * b, y + j * t, z - h), (dicke, dicke, 2 * h), mat, fase=0)]
    return o


class Bild:
    def __init__(self, skript, grund="#1f4a3c"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        K._mat.clear()
        self.ordner, self.grund, self.schilder, self.stationen, self.kalt = Path(skript).resolve().parent, grund, [], {}, set()

    def schild(self, name, ort):
        self.schilder.append((name, Vector(ort)))

    def station(self, name, teile, ort=None, kalt=False):
        """Teile, die bei einer Störung zusammen rot werden; kalt=True: eisblau, für alles, was auskühlt oder einfriert."""
        flach = []
        for t in teile:
            flach += t if isinstance(t, (list, tuple)) else [t, *t.children_recursive]
        self.stationen[name] = flach
        if kalt: self.kalt.update(flach)
        if ort: self.schild(name, ort)

    def _rechne(self, datei, art="JPEG"):
        s = bpy.context.scene; s.render.image_settings.file_format = art; s.render.filepath = str(datei); bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(str(datei), check_existing=False); w, h = i.size
        px = np.array(i.pixels[:], dtype=np.float32).reshape(h, w, 4); bpy.data.images.remove(i)
        return px

    def _faerben(self, wahl):
        """Stoffe tauschen; gibt zurück, womit man es rückgängig macht."""
        alt = []
        for o in list(bpy.context.scene.objects):
            if o.data and o.data.users > 1: o.data = o.data.copy()         # geteiltes Netz: sonst färbt eins das andere mit
            neu = wahl(o)
            if neu is None or not hasattr(o.data, "materials"): continue
            alt.append((o, list(o.data.materials), o.hide_render))
            if neu is False: o.hide_render = True; continue
            for n in range(len(o.data.materials)): o.data.materials[n] = neu
            if not len(o.data.materials): o.data.materials.append(neu)
        def zurueck():
            for o, stoffe, weg in alt:
                o.hide_render = weg
                for n, m in enumerate(stoffe): o.data.materials[n] = m
        return zurueck

    @staticmethod
    def _flach(farbe):
        """Reine Farbe ohne Licht, für die Masken."""
        m = bpy.data.materials.new("maske"); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
        e, a = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value = (*farbe, 1); t.links.new(e.outputs[0], a.inputs[0])
        return m

    def _rote_ebenen(self, name):
        """Das Modell einmal ganz rot rechnen und je Station die sichtbaren Teile ausschneiden."""
        s = bpy.context.scene; alle = {o for t in self.stationen.values() for o in t}; rot, eis = fehlt(), fehlt("#7cc4ff", .3)
        durchsichtig = {o for o in s.objects if any(m and m.get("klar") for m in getattr(o.data, "materials", []))}
        vorher = s.cycles.samples, s.cycles.use_denoising, s.view_settings.view_transform
        s.cycles.samples = min(24, s.cycles.samples)                       # einfarbig rot: weniger Strahlen reichen
        zurueck = self._faerben(lambda o: (eis if o in self.kalt else rot) if o in alle and o not in durchsichtig else None)
        ganz = self._rechne(self.ordner / f"_rot-{name}.png", "PNG"); zurueck()
        s.cycles.samples, s.cycles.use_denoising, s.view_settings.view_transform = 8, False, "Raw"; s.render.dither_intensity = 0
        namen = list(self.stationen); schwarz = self._flach((0, 0, 0)); farben = [self._flach(f) for f in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
        for a in range(0, len(namen), 3):                                  # drei Stationen je Durchgang, je eine Farbe
            drei = namen[a:a + 3]
            welche = lambda o: next((farben[i] for i, n in enumerate(drei) if o in self.stationen[n]), schwarz)
            zurueck = self._faerben(lambda o: False if o in durchsichtig else welche(o))
            masken = self._rechne(self.ordner / f"_maske-{name}.png", "PNG"); zurueck()
            for i, st in enumerate(drei):
                maske = masken[:, :, i:i + 1].clip(0, 1); maske = np.where(maske < .03, 0, maske).astype(np.float32); h, w = maske.shape[:2]
                if not maske.any(): print(f"Station {st}: in bild-{name} nicht zu sehen (verdeckt oder nur Glas), sie kann nicht rot werden")
                bild = bpy.data.images.new("e", w, h, alpha=True); bild.pixels = np.concatenate([ganz[:, :, :3] * (maske > 0), maske], 2).ravel()
                bild.file_format = "WEBP"; bild.filepath_raw = str(self.ordner / f"rot-{name}-{st}.webp"); bild.save(quality=82); bpy.data.images.remove(bild)
        s.cycles.samples, s.cycles.use_denoising, s.view_settings.view_transform = vorher; s.render.dither_intensity = 1
        for alt in [*self.ordner.glob("rot-quer-*.webp"), *self.ordner.glob("rot-hoch-*.webp")]:                      # Ebenen der Vorlage oder einer früheren Fassung
            if alt.stem.split("-", 2)[2] not in self.stationen: alt.unlink()
        for art in ("rot", "maske"): (self.ordner / f"_{art}-{name}.png").unlink(missing_ok=True)

    def _licht(self, sonne, mitte, r):
        s = bpy.context.scene
        w = s.world = bpy.data.worlds.new("welt"); w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = K._lin("#cfdcf0")
        w.node_tree.nodes["Background"].inputs[1].default_value = .55
        for richtung, art, kraft, farbe, groesse in ((sonne, "SUN", 4.4, "#ffe9c8", .03), ((1.2, -1, .8), "AREA", 9 * r * r, "#dfe8ff", r * 1.6)):
            l = bpy.data.lights.new("l", art); l.energy = kraft; l.color = K._lin(farbe)[:3]
            if art == "SUN": l.angle = groesse
            else: l.size = groesse
            o = bpy.data.objects.new("l", l); s.collection.objects.link(o)
            o.location = mitte + Vector(richtung).normalized() * r * 3
            o.rotation_euler = (mitte - o.location).to_track_quat("-Z", "Y").to_euler()

    def _fenster(self, sonne, mitte, r):
        """Fenster vor der Sonne: Lichtfeld und weiche Sprossenschatten auf dem Grund, sonst wirkt das Modell wie ausgeschnitten."""
        v = Vector(sonne).normalized(); m = K.stoff("#111111"); q = v.to_track_quat("Z", "Y")
        for x, y, b, h in ((-.75, 0, .13, 9), (.55, 0, .13, 9), (0, .62, 9, .11), (-3.9, 0, 4, 9), (3.7, 0, 4, 9), (0, 3.25, 9, 4), (0, -3.35, 9, 4)):
            o = K.kasten((0, 0, 0), (b * r, h * r, .01 * r), m, fase=0)
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q; o.location = mitte + v * r * 5 + q @ Vector((x * r, y * r, 0))
            o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False

    def _kamera(self, punkte, mitte, r, blick, groesse, feld):
        """Abstand und Verschiebung so, dass das Modell genau sein Feld füllt; der Rest bleibt ruhiger Grund für den Text."""
        s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = groesse
        c = bpy.data.cameras.new("k"); o = bpy.data.objects.new("k", c); s.collection.objects.link(o); s.camera = o
        c.lens = 75; az, el = (math.radians(g) for g in blick)
        v = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))); d = r * 5
        c.clip_end = 5000
        for _ in range(8):
            o.location = mitte + v * d; o.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
            bpy.context.view_layer.update()
            p = [world_to_camera_view(s, o, q) for q in punkte]
            x0, x1, y0, y1 = min(q.x for q in p), max(q.x for q in p), min(q.y for q in p), max(q.y for q in p)
            d *= max((x1 - x0) / (feld[2] - feld[0]), (y1 - y0) / (feld[3] - feld[1]))
        lang = max(groesse)
        c.shift_x += ((x0 + x1) / 2 - (feld[0] + feld[2]) / 2) * groesse[0] / lang
        c.shift_y += ((y0 + y1) / 2 - (1 - (feld[1] + feld[3]) / 2)) * groesse[1] / lang
        bpy.context.view_layer.update()
        return o

    def los(self, blick=(-22, 30), hoch=None, sonne=(-1, -.35, .8), fenster=True):
        fein = "fein" in sys.argv; s = bpy.context.scene
        bpy.context.view_layer.update()
        netze = [o for o in s.objects if o.type in ("MESH", "CURVE", "FONT") and not o.hide_render]
        punkte = [o.matrix_world @ Vector(e) for o in netze for e in o.bound_box]
        lo, hi = (Vector([f(p[i] for p in punkte) for i in range(3)]) for f in (min, max))
        mitte, r = (lo + hi) / 2, (hi - lo).length / 2
        K.kasten((mitte.x, mitte.y, lo.z - 1.001), (r * 400, r * 400, 1), K.stoff(self.grund, rau=.9), fase=0)
        self._licht(sonne, mitte, r)
        if fenster: self._fenster(sonne, mitte, r)
        s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.use_denoising = True; s.cycles.max_bounces = 6
        s.cycles.transparent_max_bounces = 16; s.cycles.samples = 64 if fein else 14; s.render.film_transparent = False
        s.view_settings.view_transform = "Khronos PBR Neutral"; s.view_settings.exposure = 0
        s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 90; lage = {}
        for name, (groesse, feld) in FORMATE.items():
            k = self._kamera(punkte, mitte, r, blick if name == "quer" else hoch or blick, groesse, feld)
            s.render.resolution_percentage = 100 if fein else 45
            px = self._rechne(self.ordner / f"bild-{name}.jpg")
            q = {n: world_to_camera_view(s, k, p) for n, p in self.schilder}
            lage[name] = {n: [round(p.x * 100, 1), round((1 - p.y) * 100, 1)] for n, p in q.items()}
            px = px[:int(len(px) * .06), :, :3].mean((0, 1))
            lage[name]["_grund"] = "#%02x%02x%02x" % tuple(int(c * 255 + .5) for c in px)      # unterer Rand: am Handy geht die Seite darin weiter
            if self.stationen and (fein or name == "quer"): self._rote_ebenen(name)      # grob nur quer, spart die halbe Zeit
        (self.ordner / "lage.json").write_text(json.dumps(lage, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(lage, ensure_ascii=False)); print("Ansehen:", self.ordner / "bild-quer.jpg", self.ordner / "bild-hoch.jpg")
